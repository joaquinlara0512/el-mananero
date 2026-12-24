"""Redacción con IA usando niveles gratuitos (Gemini y/o Groq). Totalmente opcional.

Si no hay claves configuradas o se agota la cuota, el periódico se arma igual en
"modo básico" (extractos de los artículos originales).
"""
from __future__ import annotations

import json
import logging
import os
import re
import time

import requests

log = logging.getLogger("mananero")

# Cada modelo tiene su propia cuota gratuita: si uno está saturado o sin cuota, se pasa al siguiente.
GEMINI_MODELS = [m for m in [os.getenv("GEMINI_MODEL"), "gemini-3.6-flash", "gemini-3.5-flash",
                             "gemini-flash-latest", "gemini-3-flash-preview", "gemini-3.5-flash-lite",
                             "gemini-3.1-flash-lite", "gemini-flash-lite-latest"] if m]
GROQ_MODELS = [m for m in [os.getenv("GROQ_MODEL"), "llama-3.3-70b-versatile",
                           "openai/gpt-oss-120b"] if m]

_dead: set[str] = set()  # modelos sin cuota en esta ejecución


def available() -> bool:
    return bool(os.getenv("GEMINI_API_KEY") or os.getenv("GROQ_API_KEY"))


def _parse_json(text: str):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text)
    text = re.sub(r",\s*([}\]])", r"\1", text)  # comas sobrantes antes de } o ]
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"(\{.*\}|\[.*\])", text, re.S)
        if m:
            return json.loads(m.group(1))
        raise


def _gemini(model: str, system: str, prompt: str) -> str:
    key = os.environ["GEMINI_API_KEY"]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    body = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.4, "responseMimeType": "application/json",
                             "maxOutputTokens": 16000},
    }
    r = requests.post(url, headers={"x-goog-api-key": key}, json=body, timeout=120)
    if r.status_code >= 400:
        raise RuntimeError(f"{r.status_code} {r.text[:300]}")
    data = r.json()
    parts = data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts if not p.get("thought"))


def _groq(model: str, system: str, prompt: str) -> str:
    key = os.environ["GROQ_API_KEY"]
    r = requests.post("https://api.groq.com/openai/v1/chat/completions", timeout=180,
                      headers={"Authorization": f"Bearer {key}"},
                      json={"model": model, "temperature": 0.4,
                            "response_format": {"type": "json_object"},
                            "messages": [{"role": "system", "content": system},
                                         {"role": "user", "content": prompt}]})
    if r.status_code >= 400:
        raise RuntimeError(f"{r.status_code} {r.text[:300]}")
    return r.json()["choices"][0]["message"]["content"]


def ask_json(system: str, prompt: str):
    """Prueba proveedores/modelos en orden hasta obtener JSON válido. None si todo falla."""
    chain = []
    if os.getenv("GEMINI_API_KEY"):
        chain += [("gemini", m) for m in GEMINI_MODELS]
    if os.getenv("GROQ_API_KEY"):
        chain += [("groq", m) for m in GROQ_MODELS]
    for ronda in range(3):  # hasta 3 vueltas por toda la cadena, con pausa entre vueltas
        if ronda:
            time.sleep(45 * ronda)
        for provider, model in chain:
            tag = f"{provider}:{model}"
            if tag in _dead:
                continue
            try:
                fn = _gemini if provider == "gemini" else _groq
                out = _parse_json(fn(model, system, prompt))
                log.info("IA ok con %s", tag)
                time.sleep(6)  # respeta el límite de solicitudes por minuto del plan gratuito
                return out
            except Exception as e:
                msg = str(e)
                log.warning("IA falló con %s (vuelta %d): %s", tag, ronda + 1, re.sub(r"\s+", " ", msg)[:300])
                if msg.startswith(("404", "400", "401", "403")) or (
                        msg.startswith("429") and ("per day" in msg.lower() or "PerDay" in msg)):
                    _dead.add(tag)  # modelo inexistente o sin cuota diaria: no reintentar hoy
    return None


SYSTEM = (
    "Eres el editor jefe de EL MAÑANERO, un periódico digital personal para un lector chileno, "
    "profesional de la salud, culto y exigente. Escribes en español neutro de Chile, con estilo "
    "periodístico sobrio, preciso y elegante, sin sensacionalismo ni clichés. Nunca inventas "
    "datos: solo usas la información de los textos fuente entregados. Respondes siempre con JSON válido."
)


def select(slots_payload: list[dict]):
    prompt = (
        "Selecciona las noticias para la edición de hoy. Para cada cupo recibirás candidatos "
        "(id, titular, fuente, resumen). Elige exactamente `n` piezas más 2 suplentes, ordenadas "
        "de mayor a menor importancia, siguiendo el criterio editorial del cupo. Evita que dos "
        "piezas traten el mismo hecho (también entre cupos distintos) y diversifica fuentes.\n\n"
        'Responde: {"<id_cupo>": [ids...], ...}\n\n'
        + json.dumps(slots_payload, ensure_ascii=False)
    )
    return ask_json(SYSTEM, prompt)


def write_section(section_name: str, articles: list[dict], medical: bool = False):
    extra = (
        "En salud: indica tipo de estudio, población o tamaño muestral, resultados principales con "
        "cifras si las hay, revista o institución, y limitaciones o cautelas. "
        if medical else ""
    )
    prompt = (
        f"Redacta las piezas de la sección «{section_name}». Para cada artículo fuente escribe:\n"
        "- titular: informativo y atractivo, máximo 95 caracteres, sin punto final.\n"
        "- bajada: 1–2 frases que resuman lo esencial (máx. 260 caracteres).\n"
        "- cuerpo: lista de 4 a 6 párrafos (en total 280–450 palabras) que expliquen el hecho, el "
        "contexto y sus consecuencias. " + extra +
        "Si la fuente está en inglés, tradúcela con naturalidad.\n"
        "- importa: una frase sobre por qué importa al lector.\n"
        "Si el texto fuente es breve, escribe menos en vez de rellenar o inventar.\n\n"
        'Responde: {"piezas": [{"id": ..., "titular": ..., "bajada": ..., "cuerpo": [...], "importa": ...}]}\n\n'
        + json.dumps([{"id": a["_id"], "titular_original": a["title"], "fuente": a["source"],
                       "texto": a["text"][:5500]} for a in articles], ensure_ascii=False)
    )
    out = ask_json(SYSTEM, prompt)
    if not out:
        return None
    piezas = out.get("piezas") if isinstance(out, dict) else out
    return {p.get("id"): p for p in (piezas or []) if isinstance(p, dict)}


def write_capsula(item: dict):
    prompt = (
        "Escribe la «Cápsula de cultura general» de hoy a partir del texto de Wikipedia adjunto. "
        "Debe ser una lectura breve y memorable (300–420 palabras), que enseñe algo de valor "
        "universal (literatura, historia, filosofía, arte, ciencia), con un dato curioso y una "
        "conexión con el presente.\n"
        f"Motivo de la elección: {item.get('motivo')}\n\n"
        'Responde: {"titular": ..., "bajada": ..., "cuerpo": [párrafos], "importa": "Dato para recordar: ..."}\n\n'
        + json.dumps({"titulo": item["title"], "texto": item["text"][:6500]}, ensure_ascii=False)
    )
    return ask_json(SYSTEM, prompt)


def translate_free(text: str, source: str = "en", target: str = "es") -> str | None:
    """Traducción automática gratuita (sin clave), usada solo como último recurso."""
    if not text or not text.strip():
        return text
    chunks, cur = [], ""
    for para in text.split("\n"):
        if len(cur) + len(para) > 4000 and cur:
            chunks.append(cur)
            cur = ""
        cur += para + "\n"
    chunks.append(cur)
    out = []
    for c in chunks:
        for intento in range(3):
            try:
                r = requests.post("https://translate.googleapis.com/translate_a/single", timeout=30,
                                  params={"client": "gtx", "sl": source, "tl": target, "dt": "t"},
                                  data={"q": c})
                r.raise_for_status()
                out.append("".join(seg[0] for seg in r.json()[0] if seg and seg[0]))
                break
            except Exception as e:
                log.warning("Traducción automática falló (intento %d): %s", intento + 1, str(e)[:120])
                time.sleep(10 * (intento + 1))
        else:
            return None
    return "".join(out).strip()
