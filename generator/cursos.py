"""Lecciones diarias progresivas (Física teórica, Filosofía): cápsulas para aprender.

Cada curso define su temario, sus fuentes confiables y su formato (ver fisica.py y filosofia.py).
Cada día se publica la lección siguiente a la última publicada; al terminar, vuelve a empezar.

Verificar fuentes:   python -m generator.cursos --verificar fisica
Lección de muestra:  python -m generator.cursos --demo filosofia 1
"""
from __future__ import annotations

import argparse
import json
import logging
import time
from pathlib import Path
from urllib.parse import unquote, urlparse

from . import cultura_cursos, fisica, filosofia, llm, sources

log = logging.getLogger("mananero")

CURSOS = {c["id"]: c for c in (fisica.CURSO, filosofia.CURSO, *cultura_cursos.CURSOS)}


def nombre_fuente(curso: dict, url: str) -> str:
    d = sources.domain(url)
    nombres = curso["nombres"]
    return nombres.get(d) or next((v for k, v in nombres.items() if d.endswith(k)), d)


def siguiente_leccion(curso: dict, data_dir: Path, hoy: str) -> int:
    """Número de lección (1..total): la siguiente a la última publicada antes de hoy."""
    total = len(curso["temario"])
    if not total:
        return 0
    for f in sorted(data_dir.glob("*.json"), reverse=True):
        if f.stem >= hoy:
            continue
        try:
            for a in json.loads(f.read_text(encoding="utf-8"))["articulos"]:
                c = a.get("curso")
                if c and (c.get("id") or a.get("seccion")) == curso["id"]:
                    return c["leccion"] % total + 1
        except Exception:
            continue
    return 1


def texto(url: str) -> str:
    """Texto de una fuente; los artículos de Wikipedia se leen por su API oficial."""
    if sources.domain(url).endswith("wikipedia.org"):
        return sources._wiki_extract(unquote(urlparse(url).path.split("/wiki/", 1)[-1]).replace("_", " "))
    it = sources.extract_article({"title": "", "link": url, "summary": "", "source": "", "published": None,
                                  "lang": "en", "peso": 1, "google_news": False, "image": None})
    return it.get("text", "")


def _texto_fuentes(curso: dict, urls: list[str]) -> list[dict]:
    out = []
    for url in urls:
        nombre = nombre_fuente(curso, url)
        t = texto(url)
        if len(t) >= 400:
            out.append({"nombre": nombre, "url": url, "texto": t[:6000]})
        else:
            log.warning("Fuente sin texto útil (%s): %s", curso["id"], url)
    return out


def leccion(curso: dict, numero: int) -> dict | None:
    """Arma la lección `numero` del curso como artículo de la edición, o None si no fue posible."""
    temario = curso["temario"]
    total = len(temario)
    if not total or not numero:
        log.error("%s: temario sin fuentes localizadas.", curso["id"])
        return None
    ambito, concepto, urls = temario[numero - 1]
    manana = temario[numero % total][1]
    fuentes = _texto_fuentes(curso, urls)
    if not fuentes or not llm.available():
        log.error("%s: lección %d sin fuentes o sin IA.", curso["nombre"], numero)
        return None
    prompt = (
        f"Escribe la lección {numero} de {total} de la sección «{curso.get('etiqueta') or curso['nombre']}» de EL MAÑANERO, "
        f"del ámbito «{curso['ambitos'][ambito]}». Tema del día: «{concepto}».\n"
        "Es una cápsula para aprender, no una noticia. Basa TODO el contenido solo en las fuentes "
        "entregadas; no inventes citas, fechas, obras ni nombres. Si citas a un autor, que sea una "
        "idea suya bien documentada en las fuentes. Avanza de lo concreto a lo profundo y, si sirve, "
        "conecta con lecciones anteriores del mismo ámbito.\n"
        + curso["instrucciones"] + "\n\n"
        + json.dumps({"fuentes": [{"nombre": f["nombre"], "texto": f["texto"]} for f in fuentes]},
                     ensure_ascii=False)
    )
    out = llm.ask_json(llm.SYSTEM, prompt)
    if not isinstance(out, dict) or not out.get("cuerpo"):
        return None
    cuerpo = out["cuerpo"] if isinstance(out["cuerpo"], list) else [p for p in str(out["cuerpo"]).split("\n") if p.strip()]
    return {
        "seccion": curso.get("seccion", curso["id"]), "seccion_nombre": curso["nombre"], "cupo": curso["id"],
        "titular": out.get("titular") or concepto, "bajada": out.get("frase") or "",
        "cuerpo": [c.strip() for c in cuerpo if c and c.strip()],
        "importa": out.get("final"), "fuente": fuentes[0]["nombre"], "url": fuentes[0]["url"],
        "titulo_original": concepto, "imagen": None, "publicado": None, "idioma_original": "es", "nota": None,
        "curso": {
            "id": curso["id"], "etiqueta": curso.get("etiqueta") or curso["nombre"],
            "leccion": numero, "total": total, "ambito": curso["ambitos"][ambito], "concepto": concepto,
            "caja": out.get("caja"), "caja_titulo": curso["caja"], "final_titulo": curso["final"],
            "manana": manana, "fuentes": [{"nombre": f["nombre"], "url": f["url"]} for f in fuentes],
        },
    }


def _verificar(curso: dict):
    ok = fail = 0
    for i, (_, _, urls) in enumerate(curso["temario"], 1):
        for url in urls:
            n = len(texto(url))
            time.sleep(1.5)
            ok += n >= 400
            fail += n < 400
            print(f"{'OK ' if n >= 400 else 'MAL'} L{i:02d} {n:6d} {url}")
    print(f"\nFuentes OK: {ok}  Fallidas: {fail}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--verificar", metavar="CURSO")
    ap.add_argument("--demo", nargs=2, metavar=("CURSO", "N"))
    a = ap.parse_args()
    if a.verificar:
        _verificar(CURSOS[a.verificar])
    if a.demo:
        print(json.dumps(leccion(CURSOS[a.demo[0]], int(a.demo[1])), ensure_ascii=False, indent=1))
