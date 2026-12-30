"""Sección «Física teórica»: una lección diaria, progresiva, en ocho ámbitos.

Cada lección se redacta a partir de fuentes institucionales o académicas (Fundación Nobel,
CERN, NASA, LIGO, Event Horizon Telescope, NIST, NOAA, Stanford Encyclopedia of Philosophy)
Es una cápsula para aprender, no una sección de noticias.

Uso de verificación:  python -m generator.fisica --verificar
Lección de muestra:   python -m generator.fisica --demo 1
"""
from __future__ import annotations

import argparse
import json
import logging
from pathlib import Path

from . import llm, sources

log = logging.getLogger("mananero")

NOBEL = "https://www.nobelprize.org/prizes/physics/{}/popular-information/"
SEP = "https://plato.stanford.edu/entries/{}/"
CERN = "https://home.cern/science/physics/{}"
WMAP = "https://map.gsfc.nasa.gov/universe/{}.html"
GRC = "https://www.grc.nasa.gov/www/k-12/airplane/{}.html"

AMBITOS = ["Gravedad", "Relatividad", "Mecánica cuántica", "Cosmología", "Agujeros negros",
           "Física de partículas", "Termodinámica", "Grandes preguntas sin resolver"]

# (ámbito, concepto, [fuentes en orden de preferencia])
TEMARIO = [
    # --- Gravedad
    (0, "Caída libre y principio de equivalencia: por qué una pluma y un martillo caen igual",
     ["https://nssdc.gsfc.nasa.gov/planetary/lunar/apollo_15_feather_drop.html", SEP.format("genrel-early"),
      "https://einstein.stanford.edu/SPACETIME/spacetime2.html"]),
    (0, "La ley de gravitación universal de Newton",
     [SEP.format("newton-principia"), SEP.format("newton")]),
    (0, "Órbitas: por qué la Luna está siempre cayendo y nunca llega",
     ["https://science.nasa.gov/learn/basics-of-space-flight/chapter5-1/",
      "https://solarsystem.nasa.gov/basics/chapter5-1/", SEP.format("newton-principia")]),
    (0, "Las mareas: la gravedad que estira",
     ["https://oceanservice.noaa.gov/education/tutorial_tides/tides02_cause.html", "https://science.nasa.gov/moon/tides/"]),
    (0, "Masa, peso e ingravidez: por qué flotan los astronautas",
     ["https://www.nasa.gov/learning-resources/for-kids-and-students/what-is-microgravity-grades-9-12/",
      "https://www.nasa.gov/learning-resources/for-kids-and-students/what-is-microgravity-grades-5-8/"]),
    (0, "Velocidad de escape: cuánto hay que correr para dejar un planeta",
     ["https://science.nasa.gov/learn/basics-of-space-flight/chapter3-1/",
      "https://solarsystem.nasa.gov/basics/chapter3-1/"]),
    (0, "Puntos de Lagrange y el problema de los tres cuerpos",
     ["https://science.nasa.gov/resource/what-is-a-lagrange-point/", SEP.format("chaos")]),
    (0, "De fuerza a geometría: la gravedad como curvatura",
     ["https://einstein.stanford.edu/SPACETIME/spacetime2.html", SEP.format("genrel-early")]),
    # --- Relatividad
    (1, "Einstein y 1905, su año milagroso",
     ["https://www.nobelprize.org/prizes/physics/1921/einstein/facts/", SEP.format("einstein-philscience"),
      SEP.format("spacetime-iframes")]),
    (1, "La velocidad de la luz es la misma para todos los observadores",
     [SEP.format("spacetime-iframes"), "https://www.nist.gov/si-redefinition/meter"]),
    (1, "Dilatación del tiempo: los relojes en movimiento atrasan",
     ["https://www.nist.gov/news-events/news/2010/09/nist-pair-aluminum-atomic-clocks-reveal-einsteins-relativity-personal-scale",
      "https://www.astronomy.ohio-state.edu/pogge.1/Ast162/Unit5/gps.html"]),
    (1, "La relatividad de la simultaneidad y la contracción de longitudes",
     [SEP.format("spacetime-convensimul"), SEP.format("spacetime-iframes")]),
    (1, "E = mc²: masa y energía son lo mismo",
     [SEP.format("equivME"), CERN.format("higgs-boson")]),
    (1, "El espacio-tiempo: el tiempo como cuarta dimensión",
     [SEP.format("spacetime-theories"), "https://einstein.stanford.edu/SPACETIME/spacetime2.html"]),
    (1, "De la relatividad especial a la general: el salto de Einstein",
     [SEP.format("genrel-early"), "https://einstein.stanford.edu/SPACETIME/spacetime2.html"]),
    (1, "Relatividad general: la materia curva el espacio-tiempo",
     ["https://einstein.stanford.edu/SPACETIME/spacetime2.html", SEP.format("genrel-early"),
      "https://einstein.stanford.edu/"]),
    (1, "El GPS: la relatividad en tu bolsillo",
     ["https://www.astronomy.ohio-state.edu/pogge.1/Ast162/Unit5/gps.html"]),
    (1, "Ondas gravitacionales: el espacio-tiempo vibra",
     ["https://www.ligo.caltech.edu/page/what-are-gw", NOBEL.format(2017)]),
    # --- Mecánica cuántica
    (2, "Los cuantos: la energía viene en paquetes",
     [SEP.format("qm"), "https://www.nobelprize.org/prizes/physics/1921/einstein/facts/"]),
    (2, "Dualidad onda-partícula y el experimento de la doble rendija",
     [SEP.format("qm"), SEP.format("qm-copenhagen")]),
    (2, "El principio de incertidumbre",
     [SEP.format("qt-uncertainty")]),
    (2, "Superposición y el problema de la medición",
     [SEP.format("qm-copenhagen"), SEP.format("qm")]),
    (2, "El efecto túnel: atravesar paredes imposibles",
     [NOBEL.format(2025), SEP.format("qm")]),
    (2, "Entrelazamiento cuántico",
     [NOBEL.format(2022), SEP.format("qt-entangle"), SEP.format("bell-theorem")]),
    (2, "El espín y el principio de exclusión de Pauli",
     [SEP.format("qt-idind"), "https://www.nobelprize.org/prizes/physics/1945/pauli/facts/"]),
    (2, "Decoherencia: por qué no vemos gatos vivos y muertos a la vez",
     [SEP.format("qm-decoherence")]),
    # --- Cosmología
    (3, "El universo se expande",
     [WMAP.format("bb_theory"), SEP.format("cosmology")]),
    (3, "El Big Bang: qué dice la teoría y qué no",
     [WMAP.format("bb_theory"), NOBEL.format(2019), SEP.format("cosmology")]),
    (3, "La radiación de fondo de microondas: la luz más antigua",
     [WMAP.format("bb_tests_cmb"), NOBEL.format(2006),
      "https://www.esa.int/Science_Exploration/Space_Science/Planck"]),
    (3, "Nucleosíntesis primordial: los primeros minutos del cosmos",
     [WMAP.format("bb_tests_ele"), WMAP.format("bb_theory")]),
    (3, "La inflación cósmica",
     [WMAP.format("bb_cosmo_infl"), SEP.format("cosmology")]),
    (3, "Materia oscura: la masa que no vemos",
     [CERN.format("dark-matter"), "https://science.nasa.gov/dark-matter/"]),
    (3, "Energía oscura y la expansión acelerada",
     [NOBEL.format(2011), "https://science.nasa.gov/dark-energy/",
      "https://newscenter.lbl.gov/2025/03/19/new-desi-results-strengthen-hints-that-dark-energy-may-evolve/"]),
    (3, "La forma y el destino del universo",
     [WMAP.format("uni_shape"), WMAP.format("uni_fate")]),
    # --- Agujeros negros
    (4, "Qué es un agujero negro",
     ["https://science.nasa.gov/universe/black-holes/", NOBEL.format(2020)]),
    (4, "El horizonte de sucesos: la frontera sin retorno",
     [NOBEL.format(2020), "https://science.nasa.gov/universe/black-holes/anatomy/"]),
    (4, "Cómo nace un agujero negro",
     ["https://science.nasa.gov/universe/black-holes/types/", "https://science.nasa.gov/universe/black-holes/"]),
    (4, "Agujeros negros supermasivos y Sagitario A*",
     [NOBEL.format(2020), "https://eventhorizontelescope.org/blog/astronomers-reveal-first-image-black-hole-heart-our-galaxy"]),
    (4, "La primera imagen de un agujero negro",
     ["https://eventhorizontelescope.org/press-release-april-10-2019-astronomers-capture-first-image-black-hole",
      "https://eventhorizontelescope.org/blog/astronomers-reveal-first-image-black-hole-heart-our-galaxy"]),
    (4, "Choques de agujeros negros escuchados por LIGO",
     ["https://www.ligo.caltech.edu/page/gw-sources", NOBEL.format(2017)]),
    (4, "Singularidades: donde la física se rompe",
     [NOBEL.format(2020), SEP.format("spacetime-singularities")]),
    (4, "La radiación de Hawking: los agujeros negros se evaporan",
     [SEP.format("spacetime-singularities")]),
    (4, "La paradoja de la información",
     [SEP.format("spacetime-singularities"), SEP.format("quantum-gravity")]),
    # --- Física de partículas
    (5, "De qué está hecha la materia: átomos, núcleos y quarks",
     [CERN.format("standard-model"), NOBEL.format(2004)]),
    (5, "El Modelo Estándar: la tabla periódica de las partículas",
     [CERN.format("standard-model")]),
    (5, "Las cuatro fuerzas fundamentales",
     [CERN.format("standard-model"), NOBEL.format(2004)]),
    (5, "Quarks y gluones: la fuerza que nunca suelta",
     [NOBEL.format(2004), CERN.format("standard-model")]),
    (5, "Leptones: el electrón y su familia",
     [CERN.format("standard-model"), NOBEL.format(2015)]),
    (5, "Neutrinos: las partículas fantasma",
     [NOBEL.format(2015), NOBEL.format(2002)]),
    (5, "Bosones: las partículas que transmiten las fuerzas",
     [CERN.format("standard-model"), NOBEL.format(2004)]),
    (5, "El bosón de Higgs: de dónde viene la masa",
     [CERN.format("higgs-boson"), NOBEL.format(2013)]),
    (5, "Antimateria",
     [CERN.format("antimatter")]),
    (5, "Aceleradores: cómo se descubre lo invisible",
     ["https://home.cern/science/accelerators/how-accelerator-works",
      "https://home.cern/science/accelerators/large-hadron-collider"]),
    # --- Termodinámica
    (6, "Temperatura y calor: qué miden realmente",
     ["https://www.nist.gov/si-redefinition/kelvin", SEP.format("statphys-statmech")]),
    (6, "Primera ley: la energía no se crea ni se destruye",
     [GRC.format("thermo1"), SEP.format("statphys-statmech")]),
    (6, "Segunda ley y entropía",
     [GRC.format("thermo2"), SEP.format("time-thermo")]),
    (6, "La flecha del tiempo",
     [SEP.format("time-thermo")]),
    (6, "Máquinas térmicas y el límite de Carnot",
     [GRC.format("carnot"), GRC.format("thermo2")]),
    (6, "El cero absoluto y la tercera ley",
     ["https://www.nist.gov/si-redefinition/kelvin", NOBEL.format(1997), NOBEL.format(2001)]),
    (6, "Información y entropía: el demonio de Maxwell",
     [SEP.format("information-entropy")]),
    (6, "La entropía de los agujeros negros",
     [SEP.format("spacetime-singularities")]),
    # --- Grandes preguntas sin resolver
    (7, "¿Por qué hay más materia que antimateria?",
     [CERN.format("matter-antimatter-asymmetry-problem"), CERN.format("antimatter")]),
    (7, "¿De qué está hecha la materia oscura?",
     [CERN.format("dark-matter"), "https://science.nasa.gov/dark-matter/"]),
    (7, "Gravedad cuántica: unir a Einstein con la cuántica",
     [SEP.format("quantum-gravity")]),
    (7, "La teoría de cuerdas",
     [SEP.format("quantum-gravity"), CERN.format("extra-dimensions-gravitons-and-tiny-black-holes")]),
    (7, "La gravedad cuántica de bucles",
     [SEP.format("quantum-gravity")]),
    (7, "¿Vivimos en un multiverso?",
     [SEP.format("fine-tuning"), SEP.format("qm-manyworlds"), SEP.format("cosmology")]),
    (7, "¿Qué es el tiempo?",
     [SEP.format("time"), SEP.format("time-thermo")]),
    (7, "¿Qué hubo antes del Big Bang?",
     [SEP.format("cosmology"), WMAP.format("bb_cosmo_infl")]),
    (7, "¿Qué ocurre realmente al medir? Las interpretaciones de la cuántica",
     [SEP.format("qm-manyworlds"), SEP.format("qm-copenhagen")]),
    (7, "¿Por qué las constantes de la naturaleza tienen esos valores?",
     [SEP.format("fine-tuning")]),
]
TOTAL = len(TEMARIO)

NOMBRES = {
    "nobelprize.org": "Fundación Nobel", "plato.stanford.edu": "Stanford Encyclopedia of Philosophy",
    "home.cern": "CERN", "map.gsfc.nasa.gov": "NASA (WMAP)", "science.nasa.gov": "NASA",
    "nasa.gov": "NASA", "nssdc.gsfc.nasa.gov": "NASA", "solarsystem.nasa.gov": "NASA",
    "grc.nasa.gov": "NASA Glenn", "ligo.caltech.edu": "LIGO (Caltech/MIT)",
    "eventhorizontelescope.org": "Event Horizon Telescope", "nist.gov": "NIST",
    "oceanservice.noaa.gov": "NOAA", "einstein.stanford.edu": "Stanford (Gravity Probe B)",
    "astronomy.ohio-state.edu": "Ohio State University", "esa.int": "Agencia Espacial Europea",
    "newscenter.lbl.gov": "Berkeley Lab", "physics.aps.org": "APS Physics",
    "quantamagazine.org": "Quanta Magazine", "sciencedaily.com": "ScienceDaily",
}


def nombre_fuente(url: str) -> str:
    d = sources.domain(url)
    return NOMBRES.get(d) or next((v for k, v in NOMBRES.items() if d.endswith(k)), d)


def siguiente_leccion(data_dir: Path, hoy: str) -> int:
    """Número de lección (1..TOTAL): la siguiente a la última publicada antes de hoy."""
    for f in sorted(data_dir.glob("*.json"), reverse=True):
        if f.stem >= hoy:
            continue
        try:
            for a in json.loads(f.read_text(encoding="utf-8"))["articulos"]:
                if a.get("fisica"):
                    return a["fisica"]["leccion"] % TOTAL + 1
        except Exception:
            continue
    return 1


def _texto_fuentes(urls: list[str]) -> list[dict]:
    out = []
    for url in urls:
        it = sources.extract_article({"title": "", "link": url, "summary": "", "source": nombre_fuente(url),
                                      "published": None, "lang": "en", "peso": 1, "google_news": False,
                                      "image": None})
        if len(it.get("text", "")) >= 400:
            out.append({"nombre": nombre_fuente(url), "url": url, "texto": it["text"][:6000]})
        else:
            log.warning("Fuente de física sin texto útil: %s", url)
    return out


def leccion(numero: int) -> dict | None:
    """Arma la lección `numero` (1..TOTAL) como artículo de la edición, o None si no fue posible."""
    ambito, concepto, urls = TEMARIO[numero - 1]
    manana = TEMARIO[numero % TOTAL][1]
    fuentes = _texto_fuentes(urls)
    if not fuentes:
        log.error("Lección %d sin fuentes disponibles.", numero)
        return None
    out = None
    if llm.available():
        prompt = (
            f"Escribe la lección {numero} de {TOTAL} de la sección «Física teórica» de EL MAÑANERO, "
            f"del ámbito «{AMBITOS[ambito]}». Concepto del día: «{concepto}».\n"
            "Lector: profesional culto, sin formación en física. Explica de forma sencilla, clara y "
            "científicamente rigurosa, sin fórmulas ni tecnicismos innecesarios (si usas un término "
            "técnico, explícalo en la misma frase). Frases cortas. Tono cercano y elegante.\n"
            "Basa TODO el contenido científico solo en las fuentes entregadas; no inventes cifras, "
            "fechas ni nombres. Es una cápsula para aprender, no una noticia: no hables de "
            "actualidad periodística. Avanza de lo concreto a lo profundo y, si sirve, conecta con "
            "lo visto en lecciones anteriores del mismo ámbito.\n\n"
            "Devuelve JSON con:\n"
            '- "titular": una pregunta intrigante sobre el concepto (máx. 80 caracteres).\n'
            '- "frase": la idea central en una sola frase (máx. 160 caracteres).\n'
            '- "cuerpo": 3 o 4 párrafos breves (2–3 frases cada uno; 180–260 palabras en total) que '
            "expliquen el concepto paso a paso, del ejemplo cotidiano a la idea profunda.\n"
            '- "imaginalo": una analogía cotidiana en 1–2 frases.\n'
            '- "recordar": la idea a retener, en una frase.\n\n'
            + json.dumps({"fuentes": [{"nombre": f["nombre"], "texto": f["texto"]} for f in fuentes]},
                         ensure_ascii=False)
        )
        out = llm.ask_json(llm.SYSTEM, prompt)
    if not isinstance(out, dict) or not out.get("cuerpo"):
        return None
    cuerpo = out["cuerpo"] if isinstance(out["cuerpo"], list) else [p for p in str(out["cuerpo"]).split("\n") if p.strip()]
    return {
        "seccion": "fisica", "seccion_nombre": "Física teórica", "cupo": "fisica",
        "titular": out.get("titular") or concepto, "bajada": out.get("frase") or "",
        "cuerpo": [c.strip() for c in cuerpo if c and c.strip()],
        "importa": out.get("recordar"), "fuente": fuentes[0]["nombre"], "url": fuentes[0]["url"],
        "titulo_original": concepto, "imagen": None, "publicado": None, "idioma_original": "es", "nota": None,
        "fisica": {
            "leccion": numero, "total": TOTAL, "ambito": AMBITOS[ambito], "concepto": concepto,
            "imaginalo": out.get("imaginalo"),
            "manana": manana,
            "fuentes": [{"nombre": f["nombre"], "url": f["url"]} for f in fuentes],
        },
    }


def _verificar():
    ok = fail = 0
    for i, (amb, concepto, urls) in enumerate(TEMARIO, 1):
        for url in urls:
            it = sources.extract_article({"title": "", "link": url, "summary": "", "source": "", "published": None,
                                          "lang": "en", "peso": 1, "google_news": False, "image": None})
            n = len(it.get("text", ""))
            estado = "OK " if n >= 400 else "MAL"
            ok += n >= 400
            fail += n < 400
            print(f"{estado} L{i:02d} {n:6d} {url}")
    print(f"\nFuentes OK: {ok}  Fallidas: {fail}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser()
    ap.add_argument("--verificar", action="store_true")
    ap.add_argument("--demo", type=int)
    a = ap.parse_args()
    if a.verificar:
        _verificar()
    if a.demo:
        print(json.dumps(leccion(a.demo), ensure_ascii=False, indent=1))
