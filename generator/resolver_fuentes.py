"""Localiza, una sola vez, las páginas fuente de las cápsulas de cultura (sin Wikipedia).

Para cada tema busca en los sitios confiables de su curso (ver cultura_cursos.SITIOS), comprueba
que la página tenga texto suficiente y guarda el resultado en generator/fuentes_cultura.json.
Se ejecuta en GitHub Actions:  python -m generator.resolver_fuentes
"""
from __future__ import annotations

import base64
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import parse_qs, unquote, urlparse

import requests

from . import cultura_cursos, sources

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
                    "(KHTML, like Gecko) Version/17.0 Safari/605.1.15", "Accept-Language": "es-CL,es;q=0.9,en;q=0.8"}
# Páginas que no son artículos (buscadores, índices, galerías).
NO = re.compile(r"/(search|tag|tags|category|categoria|quiz|list|lists|video|videos|gallery|galeria|"
                r"browse|portales/?$|buscador)|\?", re.I)


def _ddg(q: str) -> list[str]:
    r = requests.post("https://html.duckduckgo.com/html/", data={"q": q}, headers=UA, timeout=12)
    out = []
    for href in re.findall(r'class="result__a"[^>]*href="([^"]+)"', r.text):
        if "uddg=" in href:
            href = unquote(parse_qs(urlparse(href).query).get("uddg", [""])[0])
        out.append(href)
    return out


def _desenvolver(url: str) -> str:
    """Bing envuelve los resultados en bing.com/ck/a?...&u=a1<base64>: recupera la URL real."""
    url = url.replace("&amp;", "&")
    if "bing.com/ck/a" in url:
        u = parse_qs(urlparse(url).query).get("u", [""])[0]
        if u.startswith("a1"):
            try:
                return base64.urlsafe_b64decode(u[2:] + "=" * (-len(u[2:]) % 4)).decode()
            except Exception:
                return url
    return url


def _bing(q: str) -> list[str]:
    r = requests.get("https://www.bing.com/search", params={"q": q, "setlang": "es"}, headers=UA, timeout=12)
    hrefs = re.findall(r'<h2[^>]*><a[^>]+href="(https?://[^"]+)"', r.text) or \
        re.findall(r'<a[^>]+class="[^"]*tilk[^"]*"[^>]+href="(https?://[^"]+)"', r.text)
    return [_desenvolver(h) for h in hrefs]


MOTORES = [_ddg, _bing]


def buscar(consulta: str, sitio: str) -> str | None:
    for motor in MOTORES:
        try:
            for url in motor(f"site:{sitio} {consulta}"):
                if sources.domain(url).endswith(sitio) and not NO.search(url.split(sitio, 1)[-1]):
                    return url
        except Exception as e:
            print(f"  ({motor.__name__} falló: {type(e).__name__})", flush=True)
    return None


def probar_motores():
    """Deja solo los buscadores que responden con resultados desde aquí."""
    vivos = []
    for m in MOTORES:
        try:
            n = len([u for u in m("site:britannica.com Iliad") if "britannica.com" in u])
        except Exception as e:
            n = -1
        print(f"Buscador {m.__name__}: {n} resultados", flush=True)
        if n > 0:
            print("   ej.:", m("site:britannica.com Iliad")[:3], flush=True)
        if n > 0:
            vivos.append(m)
    MOTORES[:] = vivos
    if not vivos:
        sys.exit("Ningún buscador responde desde GitHub.")


def con_texto(url: str) -> bool:
    it = sources.extract_article({"title": "", "link": url, "summary": "", "source": "", "published": None,
                                  "lang": "es", "peso": 1, "google_news": False, "image": None})
    return len(it.get("text", "")) >= 600


def _resolver(curso_id: str, q: str) -> tuple[str, list[str]]:
    urls = []
    for sitio in cultura_cursos.SITIOS[curso_id]:
        url = buscar(q, sitio)
        ok = bool(url) and con_texto(url)
        print(f"{'OK ' if ok else 'MAL'} {curso_id:15s} {q[:40]:40s} {url}", flush=True)
        if ok:
            urls.append(url)
    return q, urls


def main():
    probar_motores()
    mapa = dict(cultura_cursos.FUENTES)
    tareas = [(c["id"], q) for c in cultura_cursos.CURSOS for v in c["consultas"].values() for q in v
              if not mapa.get(q)]
    t0 = time.time()
    with ThreadPoolExecutor(6) as ex:
        for q, urls in ex.map(lambda t: _resolver(*t), tareas):
            if urls:
                mapa[q] = urls
            if time.time() - t0 > 50 * 60:
                break
    cultura_cursos._MAPA.write_text(json.dumps(mapa, ensure_ascii=False, indent=1), encoding="utf-8")
    for curso in cultura_cursos.CURSOS:
        qs = [q for v in curso["consultas"].values() for q in v]
        dos = sum(len(mapa.get(q, [])) >= 2 for q in qs)
        una = sum(len(mapa.get(q, [])) == 1 for q in qs)
        print(f"\n{curso['id']}: {len(qs)} temas · con 2 fuentes {dos} · con 1 fuente {una} · sin fuente {len(qs) - dos - una}")


if __name__ == "__main__":
    main()
