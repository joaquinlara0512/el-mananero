"""Genera la edición del día de EL MAÑANERO.

Uso:  python -m generator.build            # crea la edición de hoy si no existe y renderiza
      python -m generator.build --force    # la vuelve a generar
      python -m generator.build --render   # solo vuelve a renderizar el HTML
"""
from __future__ import annotations

import argparse
import json
import logging
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from . import config, cursos, llm, render, sources

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
DATA = DOCS / "data"

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
log = logging.getLogger("mananero")


def paragraphs_from_text(text: str, max_words: int = 380) -> list[str]:
    paras = [p.strip() for p in re.split(r"\n+", text) if len(p.strip()) > 40]
    out, words = [], 0
    for p in paras:
        out.append(p)
        words += len(p.split())
        if words >= max_words:
            break
    return out or [text[:1200]]


def first_sentence(text: str, limit: int = 260) -> str:
    text = text.strip()
    m = re.match(r"(.{40,%d}?[.!?])(\s|$)" % limit, text)
    return m.group(1) if m else text[:limit].rsplit(" ", 1)[0] + ("…" if len(text) > limit else "")


def basic_piece(a: dict) -> dict:
    body = paragraphs_from_text(a["text"]) if a.get("text") else [a.get("summary") or ""]
    return {"titular": a["title"], "bajada": first_sentence(a.get("summary") or a.get("text", "")),
            "cuerpo": body, "importa": None}


def to_article(a: dict, piece: dict, section: dict, slot_id: str) -> dict:
    cuerpo = piece.get("cuerpo") or []
    if isinstance(cuerpo, str):
        cuerpo = [p for p in cuerpo.split("\n") if p.strip()]
    pub = a.get("published")
    return {
        "seccion": section["id"],
        "seccion_nombre": section["nombre"],
        "cupo": slot_id,
        "titular": (piece.get("titular") or a["title"]).strip(),
        "bajada": (piece.get("bajada") or "").strip(),
        "cuerpo": [c.strip() for c in cuerpo if c and c.strip()],
        "importa": (piece.get("importa") or None),
        "fuente": a.get("source") or sources.domain(a["url"]),
        "url": a.get("url") or a["link"],
        "titulo_original": a["title"],
        "imagen": a.get("image"),
        "publicado": pub.isoformat() if pub else None,
        "idioma_original": a.get("lang", "es"),
        "nota": piece.get("nota"),
    }


NOTA_INGLES = "Texto original en inglés"
NOTA_AUTO = "Traducción automática del original en inglés"


def asegurar_espanol(articles: list[dict], use_ai: bool, max_ai: int = 10) -> bool:
    """Garantiza que ninguna pieza quede en inglés y mejora las que quedaron sin redacción IA.

    1) Reintenta con IA pieza por pieza (peticiones pequeñas: fallan mucho menos).
    2) Si la IA no responde, traduce con un traductor automático gratuito.
    Devuelve True si cambió algo.
    """
    changed, ai_calls = False, 0
    for a in articles:
        if a.get("capsula") or a.get("importa"):
            continue
        if use_ai and ai_calls < max_ai:
            ai_calls += 1
            src = {"_id": "x", "title": a.get("titulo_original") or a["titular"], "source": a["fuente"],
                   "text": "\n\n".join(a["cuerpo"])}
            out = llm.write_section(a["seccion_nombre"], [src], medical=(a["seccion"] == "medicina"))
            p = next(iter((out or {}).values()), None) if out else None
            if p and p.get("cuerpo") and p.get("titular"):
                cuerpo = p["cuerpo"] if isinstance(p["cuerpo"], list) else [x for x in str(p["cuerpo"]).split("\n") if x.strip()]
                a.update(titular=p["titular"].strip(), bajada=(p.get("bajada") or "").strip(),
                         cuerpo=[c.strip() for c in cuerpo if c and c.strip()],
                         importa=p.get("importa") or None, nota=None)
                changed = True
                log.info("Pieza redactada en segundo intento: %s", a["titular"][:70])
                continue
        if a.get("nota") == NOTA_INGLES:
            t = llm.translate_free(a["titular"])
            b = llm.translate_free(a.get("bajada") or "")
            c = llm.translate_free("\n".join(a["cuerpo"]))
            if t and c:
                a.update(titular=t, bajada=b or "", cuerpo=[x for x in c.split("\n") if x.strip()],
                         nota=NOTA_AUTO)
                changed = True
                log.info("Pieza traducida automáticamente: %s", t[:70])
    return changed


def generate(today, now_utc) -> dict:
    use_ai = llm.available()
    log.info("Modo: %s", "IA (redacción editorial)" if use_ai else "básico (sin claves de IA)")

    # 1) Recolectar candidatos por cupo
    pools: dict[str, list[dict]] = {}
    used: list[dict] = []
    for sec in config.SECTIONS:
        for slot in sec["slots"]:
            items = sources.gather(slot["feeds"])
            cands = sources.rank_candidates(items, slot, used, now_utc, prefer_spanish=not use_ai)
            for i, c in enumerate(cands):
                c["_id"] = f"{slot['id']}-{i}"
            pools[slot["id"]] = cands
            used += cands[: slot["n"] + 2]
            log.info("Cupo %-15s %d candidatos", slot["id"], len(cands))

    # 2) Selección (IA si hay; si no, heurística)
    chosen_ids: dict[str, list[str]] = {}
    if use_ai:
        payload = [{"id_cupo": slot["id"], "n": slot["n"], "criterio": slot["criterio"],
                    "candidatos": [{"id": c["_id"], "titular": c["title"], "fuente": c["source"],
                                    "resumen": c["summary"][:220]} for c in pools[slot["id"]]]}
                   for sec in config.SECTIONS for slot in sec["slots"]]
        sel = llm.select(payload)
        if isinstance(sel, dict):
            chosen_ids = {k: [str(x) for x in v] for k, v in sel.items() if isinstance(v, list)}

    seen_links: set[str] = set()
    articles: list[dict] = []
    for sec in config.SECTIONS:
        sec_items: list[tuple[dict, dict]] = []
        for slot in sec["slots"]:
            pool = pools[slot["id"]]
            by_id = {c["_id"]: c for c in pool}
            order = [by_id[i] for i in chosen_ids.get(slot["id"], []) if i in by_id]
            order += [c for c in pool if c not in order]  # completa con heurística
            order = [c for c in order if c["link"] not in seen_links]
            # 3) Extraer texto; preferimos piezas con texto suficiente
            good, rest, i = [], [], 0
            def diverse_enough():
                return len({g["source"] for g in good}) >= min(slot["n"], 3)
            while (len(good) < slot["n"] or not diverse_enough()) and i < min(len(order), slot["n"] + 18):
                batch = order[i: i + (slot["n"] + 3 if i == 0 else 5)]
                i += len(batch)
                for f in sources.extract_many(batch):
                    if len(f["text"]) >= 500:
                        good.append(f)
                    elif len(f["text"]) >= 150:
                        rest.append(f)
            # Diversidad: como máximo 1 pieza por medio (2 si el cupo es de 5), salvo que falten.
            cap = 2 if slot["n"] >= 4 else 1
            picked, count = [], {}
            for f in good + rest:
                if len(picked) < slot["n"] and count.get(f["source"], 0) < cap:
                    picked.append(f)
                    count[f["source"]] = count.get(f["source"], 0) + 1
            for f in good + rest:
                if len(picked) < slot["n"] and f not in picked:
                    picked.append(f)
            for p in picked:
                seen_links.add(p["link"])
                sec_items.append((p, slot))
            log.info("Cupo %-15s elegidas %d/%d", slot["id"], len(picked), slot["n"])

        # 4) Redacción
        pieces = None
        if use_ai and sec_items:
            pieces = llm.write_section(sec["nombre"], [p for p, _ in sec_items],
                                       medical=(sec["id"] == "medicina"))
            if not pieces:  # segundo intento tras una pausa (cuota por minuto o servidor ocupado)
                time.sleep(90)
                pieces = llm.write_section(sec["nombre"], [p for p, _ in sec_items],
                                           medical=(sec["id"] == "medicina"))
        for p, slot in sec_items:
            piece = (pieces or {}).get(p["_id"]) or basic_piece(p)
            if p.get("lang") != "es" and not (pieces or {}).get(p["_id"]):
                piece["nota"] = NOTA_INGLES
            articles.append(to_article(p, piece, sec, slot["id"]))

        if sec["id"] in cursos.CURSOS:  # lecciones diarias (Física teórica, Filosofía)
            curso = cursos.CURSOS[sec["id"]]
            n = cursos.siguiente_leccion(curso, DATA, today.isoformat())
            art = cursos.leccion(curso, n)
            if art:
                articles.append(art)
                log.info("%s: lección %d de %d", curso["nombre"], n, len(curso["temario"]))
            else:
                log.warning("%s: no se pudo redactar la lección %d hoy.", curso["nombre"], n)

        if sec["id"] == "cultura":
            cap = sources.capsula_wikipedia(today)
            if cap:
                piece = (llm.write_capsula(cap) if use_ai else None) or {
                    "titular": cap["title"], "bajada": cap["motivo"],
                    "cuerpo": paragraphs_from_text(cap["text"], 420), "importa": None}
                art = to_article(cap, piece, sec, "capsula")
                art["capsula"] = True
                art["fuente"] = "Wikipedia en español"
                articles.append(art)

    asegurar_espanol(articles, use_ai)

    return {
        "fecha": today.isoformat(),
        "generado": now_utc.isoformat(),
        "modo": "ia" if use_ai and any(a.get("importa") for a in articles) else "basico",
        "articulos": articles,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--render", action="store_true")
    args = ap.parse_args()

    tz = ZoneInfo(config.TIMEZONE)
    now_utc = datetime.now(timezone.utc)
    today = now_utc.astimezone(tz).date()
    DATA.mkdir(parents=True, exist_ok=True)
    path = DATA / f"{today.isoformat()}.json"

    force = args.force or os.getenv("FORCE", "").lower() in ("1", "true", "yes")
    if not args.render and (force or not path.exists()):
        edition = generate(today, now_utc)
        n = len(edition["articulos"])
        log.info("Edición %s: %d/%d piezas", today, n, config.TOTAL)
        if n < 6:
            log.error("Muy pocas piezas; no se publica para no reemplazar una edición buena.")
            sys.exit(1)
        path.write_text(json.dumps(edition, ensure_ascii=False, indent=1), encoding="utf-8")
    else:
        log.info("La edición de %s ya existe.", today)
        if not args.render and path.exists():
            # Las ejecuciones posteriores del día reparan piezas que quedaron sin traducir/redactar.
            edition = json.loads(path.read_text(encoding="utf-8"))
            if asegurar_espanol(edition["articulos"], llm.available()):
                path.write_text(json.dumps(edition, ensure_ascii=False, indent=1), encoding="utf-8")
                log.info("Edición reparada.")

    render.render_all(DOCS)


if __name__ == "__main__":
    main()
