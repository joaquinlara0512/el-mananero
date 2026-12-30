# El Mañanero

Periódico digital personal que se arma solo cada madrugada y queda listo para leer en el iPhone como app instalable.

**16 piezas diarias:** Medicina y salud (3: 1 internacional + 2 de Chile) · Chile y actualidad (3) · Ciencia y tecnología (1) · Física teórica (1 lección) · Economía y sociedad (2: Chile + internacional) · Cultura (4: actualidad + cápsulas de Literatura, Cultura general y Cultura de Chile) · Filosofía (1 lección) · Fútbol chileno (1).

## Cómo funciona (costo $0)

```
GitHub Actions (≈04:17 Chile, todos los días)
  ├─ lee ~40 fuentes RSS reales (NEJM, Lancet, NIH, OMS, STAT, BBC Mundo, El País,
  │  La Tercera, CIPER, El Mostrador, MIT Tech Review… + Google Noticias Chile)
  ├─ filtra lo reciente, elimina duplicados y ordena por relevancia
  ├─ descarga el texto de cada artículo original
  ├─ (opcional) IA gratuita (Gemini o Groq) elige y redacta en español
  ├─ cápsulas de cultura (Wikipedia en español), física y filosofía (fuentes académicas)
  └─ genera HTML estático → GitHub Pages (app instalable / PWA)
```

- **Sin clave de IA** funciona igual en *modo básico*: titular original y extracto de la nota.
- **Con clave gratuita de Gemini** (recomendado): titulares, bajadas y desarrollos de 300–450 palabras en español, traducción de fuentes en inglés y la sección «Por qué importa». El modelo solo usa el texto de la fuente; cada pieza enlaza a la publicación original.
- Si la IA falla o se agota la cuota, esa sección cae automáticamente al modo básico. La edición nunca queda vacía.

## Puesta en marcha (una sola vez)

1. **Repositorio público** en GitHub con este código (GitHub Pages es gratis en repos públicos).
2. **Settings → Pages → Build and deployment → Source: _GitHub Actions_.**
3. **Clave gratuita de IA (recomendado):** entra a <https://aistudio.google.com/apikey>, crea una API key (sin tarjeta) y guárdala en **Settings → Secrets and variables → Actions → New repository secret** con el nombre `GEMINI_API_KEY`.
   Opcional, como respaldo: clave gratuita de <https://console.groq.com/keys> como `GROQ_API_KEY`.
4. **Actions → «Edición diaria» → Run workflow** para generar la primera edición ahora.
5. En el iPhone abre `https://<tu-usuario>.github.io/<repo>/` en **Safari** → botón **Compartir** → **Agregar a pantalla de inicio**.

Desde ahí, cada mañana la app muestra la edición del día. También funciona sin conexión con lo último que descargó.

## Personalizar

- Fuentes, cupos y criterios editoriales: `generator/config.py`.
- Instrucciones de redacción de la IA: `generator/llm.py`.
- Diseño: `docs/assets/style.css` y `generator/templates/`.
- Hora de publicación: `cron` en `.github/workflows/edicion.yml` (está en UTC).

## Comandos locales

```bash
pip install -r requirements.txt
python -m generator.build           # edición de hoy (si no existe)
python -m generator.build --force   # regenerar
python -m generator.build --render  # solo rehacer el HTML
```
