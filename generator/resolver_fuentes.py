"""Localiza, una sola vez, las páginas fuente de las cápsulas de cultura (sin Wikipedia).

Para cada tema busca en los sitios confiables de su curso (ver cultura_cursos.SITIOS), comprueba
que la página tenga texto suficiente y guarda el resultado en generator/fuentes_cultura.json.
Se ejecuta en GitHub Actions:  python -m generator.resolver_fuentes
"""
from __future__ import annotations

import json
import re
import time
from urllib.parse import parse_qs, unquote, urlparse

import requests

from . import cultura_cursos, sources

UA = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
                    "(KHTML, like Gecko) Version/17.0 Safari/605.1.15", "Accept-Language": "es-CL,es;q=0.9,en;q=0.8"}
# Páginas que no son artículos (buscadores, índices, galerías).
NO = re.compile(r"/(search|tag|tags|category|categoria|quiz|list|lists|video|videos|gallery|galeria|"
                r"browse|portales/?$|buscador)|\?", re.I)


def _ddg(q: str) -> list[str]:
    r = requests.post("https://html.duckduckgo.com/html/", data={"q": q}, headers=UA, timeout=25)
    out = []
    for href in re.findall(r'class="result__a"[^>]*href="([^"]+)"', r.text):
        if "uddg=" in href:
            href = unquote(parse_qs(urlparse(href).query).get("uddg", [""])[0])
        out.append(href)
    return out


def _bing(q: str) -> list[str]:
    r = requests.get("https://www.bing.com/search", params={"q": q, "setlang": "es"}, headers=UA, timeout=25)
    return re.findall(r'<h2[^>]*><a[^>]+href="(https?://[^"]+)"', r.text)


def buscar(consulta: str, sitio: str) -> str | None:
    for motor in (_ddg, _bing):
        try:
            for url in motor(f"site:{sitio} {consulta}"):
                if sources.domain(url).endswith(sitio) and not NO.search(url.split(sitio, 1)[-1]):
                    return url
        except Exception as e:
            print(f"  ({motor.__name__} falló: {e})")
        time.sleep(1.5)
    return None


def con_texto(url: str) -> bool:
    it = sources.extract_article({"title": "", "link": url, "summary": "", "source": "", "published": None,
                                  "lang": "es", "peso": 1, "google_news": False, "image": None})
    return len(it.get("text", "")) >= 600


def main():
    mapa = dict(cultura_cursos.FUENTES)
    for curso in cultura_cursos.CURSOS:
        for tema, consultas in curso["consultas"].items():
            for q in consultas:
                if len(mapa.get(q, [])) >= 2:
                    continue
                urls = []
                for sitio in cultura_cursos.SITIOS[curso["id"]]:
                    url = buscar(q, sitio)
                    ok = bool(url) and con_texto(url)
                    print(f"{'OK ' if ok else 'MAL'} {curso['id']:15s} {q[:40]:40s} {url}")
                    if ok:
                        urls.append(url)
                    time.sleep(1)
                if urls:
                    mapa[q] = urls
    cultura_cursos._MAPA.write_text(json.dumps(mapa, ensure_ascii=False, indent=1), encoding="utf-8")
    for curso in cultura_cursos.CURSOS:
        qs = [q for v in curso["consultas"].values() for q in v]
        dos = sum(len(mapa.get(q, [])) >= 2 for q in qs)
        una = sum(len(mapa.get(q, [])) == 1 for q in qs)
        print(f"\n{curso['id']}: {len(qs)} temas · con 2 fuentes {dos} · con 1 fuente {una} · sin fuente {len(qs) - dos - una}")


if __name__ == "__main__":
    main()
