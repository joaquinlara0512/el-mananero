"""Recolección de noticias: feeds RSS, extracción de texto y cápsula de Wikipedia."""
from __future__ import annotations

import concurrent.futures as cf
import html
import logging
import re
import time
from datetime import datetime, timedelta, timezone
from difflib import SequenceMatcher
from urllib.parse import urlparse, quote

import feedparser
import requests

log = logging.getLogger("mananero")

UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 "
      "(KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")
HEADERS = {"User-Agent": UA, "Accept-Language": "es-CL,es;q=0.9,en;q=0.8"}
WIKI_HEADERS = {"User-Agent": "ElMananero/1.0 (periodico personal; uso no comercial)"}

session = requests.Session()
session.headers.update(HEADERS)


# ---------------------------------------------------------------- utilidades
def clean_html(text: str | None) -> str:
    if not text:
        return ""
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    return re.sub(r"\s+", " ", text).strip()


def domain(url: str) -> str:
    host = urlparse(url).netloc.lower()
    return host[4:] if host.startswith("www.") else host


_COMUNES = {"El", "La", "Los", "Las", "Un", "Una", "En", "Por", "Con", "Del", "Chile", "Chilean",
            "The", "A", "An", "In", "De", "Al", "Tras", "Gobierno", "Estados", "Unidos", "EE.", "UU."}


def _nombres(t: str) -> set[str]:
    return {w.strip(".,:;«»\"'()¿?¡!") for w in t.split()
            if w[:1].isupper() and len(w) > 2} - _COMUNES


def similar(a: str, b: str, nombres: bool = False) -> float:
    """Parecido entre titulares: texto casi igual o, con nombres=True, mismos nombres propios."""
    ratio = SequenceMatcher(None, a.lower(), b.lower()).ratio()
    if nombres and len(_nombres(a) & _nombres(b)) >= 2:
        return max(ratio, 0.9)
    return ratio


# ---------------------------------------------------------------- feeds
def _parse_date(entry) -> datetime | None:
    for key in ("published_parsed", "updated_parsed"):
        t = entry.get(key)
        if t:
            try:
                return datetime(*t[:6], tzinfo=timezone.utc)
            except Exception:
                pass
    return None


def fetch_feed(feed: dict) -> list[dict]:
    url = feed["url"]
    try:
        r = session.get(url, timeout=20)
        r.raise_for_status()
        parsed = feedparser.parse(r.content)
    except Exception as e:
        log.warning("Feed falló %s: %s", url[:90], e)
        return []
    is_gn = "news.google.com" in url
    items = []
    feed_title = clean_html(parsed.feed.get("title", "")) or domain(url)
    for e in parsed.entries[:40]:
        title = clean_html(e.get("title"))
        link = e.get("link") or ""
        if not title or not link:
            continue
        if title.startswith(("STAT+", "Opinion:", "Opinión:")):
            continue  # contenido de pago u opinión
        title = re.sub(r"^\[[^\]]{1,30}\]\s*", "", title)  # "[Articles] ..." de revistas
        source = feed_title
        if is_gn:
            src = e.get("source") or {}
            source = (src.get("title") if isinstance(src, dict) else None) or ""
            if " - " in title:
                title, _, tail = title.rpartition(" - ")
                source = source or tail
            summary = ""  # en Google Noticias el resumen es solo el titular
        else:
            summary = clean_html(e.get("summary") or e.get("description"))
        image = None
        for m in (e.get("media_content") or []) + (e.get("media_thumbnail") or []):
            if m.get("url"):
                image = m["url"]
                break
        items.append({
            "title": title.strip(),
            "link": link,
            "summary": summary[:600],
            "source": source.strip() or domain(link),
            "published": _parse_date(e),
            "lang": feed.get("lang", "es"),
            "peso": feed.get("peso", 1.0),
            "google_news": is_gn,
            "image": image,
        })
    log.info("Feed ok (%2d): %s", len(items), url[:90])
    return items


def gather(feeds: list[dict]) -> list[dict]:
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        results = list(ex.map(fetch_feed, feeds))
    return [it for r in results for it in r]


def rank_candidates(items: list[dict], slot: dict, used: list[dict], now: datetime,
                    prefer_spanish: bool, limit: int = 28) -> list[dict]:
    """Filtra por recencia, elimina duplicados y ordena con una heurística simple."""
    kws = [k.lower() for k in slot.get("keywords", [])]
    out: list[dict] = []
    for hours in (36, 72, 24 * 7):
        out = []
        for it in items:
            pub = it["published"]
            if pub and now - pub > timedelta(hours=hours):
                continue
            if pub and pub - now > timedelta(hours=6):
                continue
            text = f" {it['title']} {it['summary']} ".lower()
            hits = sum(1 for k in kws if k in text)
            if slot.get("require") and kws and hits == 0:
                continue
            if any(x in text for x in slot.get("excluir", [])):
                continue
            age_h = (now - pub).total_seconds() / 3600 if pub else 30
            score = it["peso"] * (1.0 + 0.35 * min(hits, 4)) * (1.0 - min(age_h, 72) / 110)
            if prefer_spanish and it["lang"] != "es":
                score *= 0.6
            if it["google_news"]:
                score *= 0.7  # enlaces indirectos: más difíciles de leer completos
            it = dict(it, score=round(score, 4))
            out.append(it)
        if len(out) >= slot["n"] * 3:
            break
    out.sort(key=lambda x: x["score"], reverse=True)

    unique: list[dict] = []
    for it in out:
        if any(it["link"] == u["link"] or similar(it["title"], u["title"], nombres=True) > 0.72
               for u in unique):
            continue
        if any(it["link"] == u["link"] or similar(it["title"], u["title"]) > 0.72 for u in used):
            continue
        unique.append(it)
        if len(unique) >= limit:
            break
    return unique


# ---------------------------------------------------------------- artículos
def resolve_google_news(url: str) -> str:
    if "news.google.com" not in url:
        return url
    try:
        from googlenewsdecoder import gnewsdecoder
        res = gnewsdecoder(url, interval=1)
        if res.get("status") and res.get("decoded_url"):
            return res["decoded_url"]
        log.info("Google Noticias no decodificado: %s", str(res.get("message"))[:120])
    except Exception as e:
        log.info("No se pudo decodificar enlace de Google Noticias: %s", e)
    return url


def extract_article(item: dict) -> dict:
    """Devuelve el item con 'url' (original), 'text' y quizá 'image'."""
    import trafilatura

    url = resolve_google_news(item["link"])
    item = dict(item, url=url, text="")
    if "news.google.com" in url:
        item["text"] = item.get("summary", "")
        return item
    try:
        r = session.get(url, timeout=20)
        if r.status_code >= 400:
            raise RuntimeError(f"HTTP {r.status_code}")
        raw = r.text
        text = trafilatura.extract(raw, url=url, include_comments=False, include_tables=False,
                                   favor_precision=True) or ""
        meta = trafilatura.extract_metadata(raw, default_url=url)
        if meta is not None:
            if not item.get("image") and getattr(meta, "image", None):
                item["image"] = meta.image
            if getattr(meta, "sitename", None) and item["google_news"]:
                item["source"] = item["source"] or meta.sitename
        item["text"] = text.strip()
    except Exception as e:
        log.info("Extracción falló %s: %s", url[:90], e)
    if len(item["text"]) < 200 and item.get("summary"):
        item["text"] = (item["text"] + "\n\n" + item["summary"]).strip()
    return item


def extract_many(items: list[dict]) -> list[dict]:
    # Google Noticias limita las consultas en paralelo: esos enlaces van de a uno.
    workers = 2 if any(i["google_news"] for i in items) else 6
    with cf.ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(extract_article, items))


# ---------------------------------------------------------------- cápsula
def _wiki_extract(title: str, chars: int = 7000) -> str:
    try:
        for intento in range(4):  # Wikipedia limita la velocidad: reintentar con espera creciente
            r = requests.get("https://es.wikipedia.org/w/api.php", headers=WIKI_HEADERS, timeout=20, params={
                "action": "query", "prop": "extracts", "explaintext": 1, "titles": title,
                "format": "json", "redirects": 1,
            })
            if r.status_code == 200 and r.text.lstrip().startswith("{"):
                break
            time.sleep(10 * (intento + 1))
        pages = r.json()["query"]["pages"]
        text = next(iter(pages.values())).get("extract", "")
        text = re.split(r"\n==\s*(Referencias|Véase también|Notas|Bibliografía|Enlaces externos)\s*==", text)[0]
        return text[:chars]
    except Exception as e:
        log.warning("Wikipedia extract falló (%s): %s", title, e)
        return ""


def capsula_wikipedia(today) -> dict | None:
    """Artículo destacado del día en Wikipedia en español; si no hay, una efeméride."""
    url = f"https://es.wikipedia.org/api/rest_v1/feed/featured/{today:%Y/%m/%d}"
    try:
        data = requests.get(url, headers=WIKI_HEADERS, timeout=20).json()
    except Exception as e:
        log.warning("Wikipedia featured falló: %s", e)
        data = {}

    candidates = []
    tfa = data.get("tfa")
    if tfa:
        candidates.append(("Artículo destacado", tfa))
    for ev in (data.get("onthisday") or [])[:12]:
        for p in ev.get("pages", [])[:1]:
            candidates.append((f"Un día como hoy, {ev.get('year')}: {clean_html(ev.get('text'))}", p))
    if not candidates:  # respaldo: efemérides del día
        try:
            r = requests.get(f"https://es.wikipedia.org/api/rest_v1/feed/onthisday/selected/{today:%m/%d}",
                             headers=WIKI_HEADERS, timeout=20).json()
            for ev in (r.get("selected") or [])[:12]:
                for p in ev.get("pages", [])[:1]:
                    candidates.append((f"Un día como hoy, {ev.get('year')}: {clean_html(ev.get('text'))}", p))
        except Exception as e:
            log.warning("Efemérides fallaron: %s", e)

    # Elegimos de forma determinista según el día para variar entre efemérides.
    if candidates and candidates[0][0] != "Artículo destacado":
        candidates = candidates[today.toordinal() % len(candidates):] + candidates
    for motivo, page in candidates:
        title = page.get("titles", {}).get("canonical") or page.get("title")
        if not title:
            continue
        text = _wiki_extract(title)
        if len(text) < 600:
            continue
        display = page.get("titles", {}).get("normalized") or title.replace("_", " ")
        return {
            "title": display,
            "link": f"https://es.wikipedia.org/wiki/{quote(title)}",
            "url": f"https://es.wikipedia.org/wiki/{quote(title)}",
            "summary": clean_html(page.get("extract", "")),
            "text": text,
            "source": "Wikipedia",
            "motivo": motivo,
            "image": (page.get("originalimage") or page.get("thumbnail") or {}).get("source"),
            "published": None,
            "lang": "es",
        }
    return None


def wait(seconds: float):
    time.sleep(seconds)
