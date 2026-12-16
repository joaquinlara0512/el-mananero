"""Convierte las ediciones (JSON) en páginas HTML estáticas."""
from __future__ import annotations

import json
import re
from datetime import date, datetime
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, select_autoescape

from . import config

DIAS = ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
ROMANOS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]

env = Environment(loader=FileSystemLoader(Path(__file__).parent / "templates"),
                  autoescape=select_autoescape(["html"]), trim_blocks=True, lstrip_blocks=True)


def fecha_larga(d: date) -> str:
    return f"{DIAS[d.weekday()]} {d.day} de {MESES[d.month - 1]} de {d.year}"


def fecha_corta(iso: str | None) -> str:
    if not iso:
        return ""
    d = datetime.fromisoformat(iso)
    return f"{d.day} {MESES[d.month - 1][:3]}."


def minutos(a: dict) -> int:
    words = sum(len(p.split()) for p in a["cuerpo"]) + len(a.get("bajada", "").split())
    return max(1, round(words / 220))


env.filters.update(fecha_corta=fecha_corta, minutos=minutos)
env.globals.update(NOMBRE=config.NOMBRE, ROMANOS=ROMANOS)


def _write(path: Path, html: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    html = re.sub(r"\n\s*\n+", "\n", html)
    path.write_text(html, encoding="utf-8")


def render_edition(docs: Path, ed: dict, numero: int, prev_date: str | None, is_latest: bool):
    d = date.fromisoformat(ed["fecha"])
    arts = ed["articulos"]
    for i, a in enumerate(arts, 1):
        a["n"] = i
        a["slug"] = f"{i:02d}.html"
    secciones = []
    for sec in config.SECTIONS:
        items = [a for a in arts if a["seccion"] == sec["id"]]
        if items:
            secciones.append({"id": sec["id"], "nombre": sec["nombre"], "items": items})
    ctx = dict(ed=ed, fecha=fecha_larga(d), fecha_iso=ed["fecha"], numero=numero,
               secciones=secciones, total=len(arts), prev_date=prev_date, is_latest=is_latest)

    base = docs / "e" / ed["fecha"]
    _write(base / "index.html", env.get_template("portada.html").render(**ctx, root="../../", here=""))
    if is_latest:
        _write(docs / "index.html", env.get_template("portada.html").render(**ctx, root="", here=f"e/{ed['fecha']}/"))
    for i, a in enumerate(arts):
        prev_a = arts[i - 1] if i > 0 else None
        next_a = arts[i + 1] if i + 1 < len(arts) else None
        _write(base / a["slug"], env.get_template("articulo.html").render(
            a=a, prev=prev_a, next=next_a, fecha=fecha_larga(d), fecha_iso=ed["fecha"],
            numero=numero, total=len(arts), root="../../"))


def render_all(docs: Path):
    files = sorted((docs / "data").glob("*.json"))
    eds = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    if not eds:
        return
    for i, ed in enumerate(eds):
        render_edition(docs, ed, i + 1, eds[i - 1]["fecha"] if i else None, i == len(eds) - 1)
    archivo = [{"fecha": ed["fecha"], "larga": fecha_larga(date.fromisoformat(ed["fecha"])),
                "numero": i + 1, "lead": ed["articulos"][0]["titular"] if ed["articulos"] else ""}
               for i, ed in enumerate(eds)][::-1]
    _write(docs / "archivo.html", env.get_template("archivo.html").render(archivo=archivo, root=""))
    (docs / "latest.json").write_text(json.dumps({"fecha": eds[-1]["fecha"]}), encoding="utf-8")
