"""Configuración editorial de EL MAÑANERO: secciones, cupos y fuentes.

Cada sección tiene uno o más "cupos" (slots). Cada cupo define cuántas piezas
aporta y de qué fuentes RSS se alimenta. Para agregar o quitar medios basta
con editar las listas de `feeds`. Si un feed falla, se ignora y se registra
en el log; las búsquedas de Google Noticias actúan como red de seguridad.
"""
from urllib.parse import quote

TIMEZONE = "America/Santiago"
NOMBRE = "El Mañanero"


def gn(query: str, when: str = "1d") -> str:
    """Búsqueda en Google Noticias (edición Chile, español)."""
    q = f"{query} when:{when}" if when else query
    return f"https://news.google.com/rss/search?q={quote(q)}&hl=es-419&gl=CL&ceid=CL:es-419"


GN_TOP_CL = "https://news.google.com/rss?hl=es-419&gl=CL&ceid=CL:es-419"
GN_WORLD = "https://news.google.com/rss/headlines/section/topic/WORLD?hl=es-419&gl=CL&ceid=CL:es-419"
GN_HEALTH = "https://news.google.com/rss/headlines/section/topic/HEALTH?hl=es-419&gl=CL&ceid=CL:es-419"
GN_SCIENCE = "https://news.google.com/rss/headlines/section/topic/SCIENCE?hl=es-419&gl=CL&ceid=CL:es-419"
GN_TECH = "https://news.google.com/rss/headlines/section/topic/TECHNOLOGY?hl=es-419&gl=CL&ceid=CL:es-419"

ELPAIS = "https://feeds.elpais.com/mrss-s/pages/ep/site/elpais.com/section/{}/portada"
LATERCERA = "https://www.latercera.com/arc/outboundfeeds/rss/category/{}/?outputType=xml"

# peso: prioridad relativa de la fuente (1.0 normal). lang: "en" se traduce con IA.
SECTIONS = [
    {
        "id": "medicina",
        "nombre": "Medicina y salud",
        "slots": [
            {
                "id": "medicina",
                "n": 1,
                "criterio": (
                    "Investigaciones médicas, ensayos y estudios clínicos, nuevos tratamientos, "
                    "farmacología, aprobaciones regulatorias, guías clínicas y salud pública. "
                    "Prioriza evidencia publicada en revistas o anunciada por agencias (NIH, OMS, FDA, "
                    "EMA, Minsal). Evita notas de estilo de vida triviales o publicidad. Diversifica "
                    "especialidades y fuentes."
                ),
                "keywords": ["estudio", "ensayo", "clínic", "tratamiento", "fármaco", "vacuna",
                             "paciente", "trial", "study", "patients", "drug", "therapy", "fda",
                             "cáncer", "cancer", "guía", "guideline", "salud pública", "minsal"],
                "feeds": [
                    {"url": "https://www.sciencedaily.com/rss/health_medicine.xml", "lang": "en"},
                    {"url": "https://medicalxpress.com/rss-feed/", "lang": "en"},
                    {"url": "https://www.statnews.com/feed/", "lang": "en", "peso": 1.2},
                    {"url": "https://www.nih.gov/news-releases/feed.xml", "lang": "en", "peso": 1.2},
                    {"url": "https://www.who.int/rss-feeds/news-english.xml", "lang": "en"},
                    {"url": "https://www.nejm.org/action/showFeed?jc=nejm&type=etoc&feed=rss", "lang": "en", "peso": 1.3},
                    {"url": "https://www.thelancet.com/rssfeed/lancet_online.xml", "lang": "en", "peso": 1.3},
                    {"url": ELPAIS.format("salud"), "lang": "es"},
                    {"url": GN_HEALTH, "lang": "es"},
                    {"url": gn('"estudio" OR "ensayo clínico" OR "investigadores" salud'), "lang": "es"},
                ],
            },
            {
                "id": "medicina_chile",
                "n": 2,
                "criterio": (
                    "Medicina y salud EN CHILE: Minsal, ISP, Fonasa, hospitales y clínicas chilenas, "
                    "investigaciones de universidades chilenas, campañas sanitarias, brotes, listas de "
                    "espera, políticas de salud y guías clínicas nacionales. Debe ser una noticia "
                    "chilena, no internacional."
                ),
                "keywords": ["salud", "minsal", "hospital", "médic", "paciente", "enfermedad", "vacuna",
                             " isp", "fonasa", "isapre", "cáncer", "virus", "tratamiento", "cirugía",
                             "clínica", "sanitari", "epidemi", "brote", "influenza", "covid",
                             "medicamento", "fármaco", "urgencia", "lista de espera",
                             "seremi", "cesfam", "salud mental"],
                "require": True,
                "excluir": ["detenido", "homicidio", "asesin", "matar", "crimen", "robo", "baleado",
                            "carabineros", "fiscalía", "formalizado", "femicidio", "accidente de tránsito",
                            "comercio", "ventas", "retail", "minorista", "bolsa", "dólar"],
                "feeds": [
                    {"url": gn("Minsal OR \"salud pública\" Chile"), "lang": "es", "peso": 1.1},
                    {"url": gn("Chile salud hospital OR Fonasa OR ISP OR \"lista de espera\""), "lang": "es"},
                    {"url": gn("Chile estudio OR investigación médicos OR universidad salud"), "lang": "es"},
                    {"url": "https://www.latercera.com/arc/outboundfeeds/rss/?outputType=xml", "lang": "es"},
                    {"url": "https://www.cooperativa.cl/noticias/site/tax/port/all/rss_3___1.xml", "lang": "es"},
                    {"url": "https://www.theclinic.cl/feed/", "lang": "es"},
                ],
            },
        ],
    },
    {
        "id": "actualidad",
        "nombre": "Chile y actualidad",
        "slots": [
            {
                "id": "chile",
                "n": 2,
                "criterio": "Las noticias nacionales más relevantes del día en Chile (política, sociedad, regiones, justicia). Evita crónica roja menor y farándula.",
                "keywords": ["chile", "gobierno", "congreso", "senado", "presidente", "ministro"],
                "feeds": [
                    {"url": GN_TOP_CL, "lang": "es", "peso": 1.2},
                    {"url": "https://www.latercera.com/arc/outboundfeeds/rss/?outputType=xml", "lang": "es"},
                    {"url": "https://www.cooperativa.cl/noticias/site/tax/port/all/rss_3___1.xml", "lang": "es"},
                    {"url": "https://www.theclinic.cl/feed/", "lang": "es"},
                    {"url": "https://www.ciperchile.cl/feed/", "lang": "es", "peso": 1.1},
                ],
            },
            {
                "id": "mundo",
                "n": 1,
                "criterio": "La noticia internacional más importante del día (geopolítica, conflictos, elecciones, acuerdos globales).",
                "keywords": [],
                "feeds": [
                    {"url": "https://feeds.bbci.co.uk/mundo/rss.xml", "lang": "es", "peso": 1.1},
                    {"url": ELPAIS.format("internacional"), "lang": "es"},
                    {"url": "https://rss.dw.com/xml/rss-sp-all", "lang": "es"},
                    {"url": GN_WORLD, "lang": "es"},
                ],
            },
        ],
    },
    {
        "id": "ciencia",
        "nombre": "Ciencia y tecnología",
        "slots": [
            {
                "id": "ciencia",
                "n": 1,
                "criterio": (
                    "Ciencia y tecnología, preferentemente inteligencia artificial y/o su aplicación en "
                    "medicina. Idealmente sobre IA. Evita reseñas de productos y "
                    "rumores de lanzamientos."
                ),
                "keywords": ["inteligencia artificial", " ia ", "ai ", "artificial intelligence",
                             "machine learning", "modelo", "llm", "medic", "salud", "health",
                             "openai", "anthropic", "google deepmind"],
                "feeds": [
                    {"url": "https://www.technologyreview.com/feed/", "lang": "en", "peso": 1.2},
                    {"url": "https://www.sciencedaily.com/rss/computers_math/artificial_intelligence.xml", "lang": "en"},
                    {"url": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", "lang": "en"},
                    {"url": ELPAIS.format("tecnologia"), "lang": "es"},
                    {"url": ELPAIS.format("ciencia"), "lang": "es"},
                    {"url": "https://feeds.weblogssl.com/xataka2", "lang": "es"},
                    {"url": gn('"inteligencia artificial" medicina OR salud OR médicos'), "lang": "es", "peso": 1.1},
                    {"url": gn('"inteligencia artificial"'), "lang": "es"},
                    {"url": GN_SCIENCE, "lang": "es"},
                ],
            }
        ],
    },
    {
        # Lección diaria de física teórica (ver generator/fisica.py): sin cupos de noticias.
        "id": "fisica",
        "nombre": "Física teórica",
        "slots": [],
    },
    {
        "id": "economia",
        "nombre": "Economía y sociedad",
        "slots": [
            {
                "id": "economia_chile",
                "n": 1,
                "criterio": "Economía, finanzas o cambios sociales relevantes EN CHILE (Banco Central, IPC, empleo, pensiones, mercado, políticas públicas).",
                "keywords": ["banco central", "ipc", "imacec", "dólar", "desempleo", "pensiones",
                             "economía", "inflación", "tasa", "hacienda", "cobre"],
                "feeds": [
                    {"url": LATERCERA.format("pulso"), "lang": "es", "peso": 1.1},
                    {"url": gn("economía Chile OR \"Banco Central\" OR IPC OR Imacec OR desempleo"), "lang": "es"},
                ],
            },
            {
                "id": "economia_mundo",
                "n": 1,
                "criterio": "Economía, finanzas o transformaciones sociales a nivel INTERNACIONAL (mercados globales, bancos centrales, comercio, trabajo, demografía).",
                "keywords": ["economía", "mercados", "inflación", "reserva federal", "aranceles",
                             "comercio", "pib", "bolsa", "empleo"],
                "feeds": [
                    {"url": ELPAIS.format("economia"), "lang": "es", "peso": 1.1},
                    {"url": "https://rss.dw.com/xml/rss-sp-eco", "lang": "es"},
                    {"url": gn("economía mundial OR \"Reserva Federal\" OR mercados globales OR aranceles"), "lang": "es"},
                ],
            },
        ],
    },
    {
        "id": "cultura",
        "nombre": "Cultura",
        "slots": [
            {
                "id": "cultura",
                "n": 1,
                "criterio": "Actualidad cultural: literatura, arte, cine, música, teatro, patrimonio. Prefiere lo sustantivo (premios, estrenos relevantes, exposiciones, libros) por sobre la farándula.",
                "keywords": ["libro", "novela", "exposición", "museo", "película", "cine", "festival",
                             "premio", "música", "teatro", "artista", "escritor"],
                "feeds": [
                    {"url": ELPAIS.format("cultura"), "lang": "es", "peso": 1.1},
                    {"url": ELPAIS.format("babelia"), "lang": "es"},
                    {"url": LATERCERA.format("culto"), "lang": "es"},
                    {"url": gn("cultura Chile libro OR exposición OR cine OR teatro"), "lang": "es"},
                ],
            },
            # Además, tres cápsulas progresivas: Literatura, Cultura general y Cultura de Chile (ver cultura_cursos.py).
        ],
    },
    {
        # Cápsula diaria de filosofía (ver generator/filosofia.py): sin cupos de noticias.
        "id": "filosofia",
        "nombre": "Filosofía",
        "slots": [],
    },
    {
        "id": "futbol",
        "nombre": "Fútbol chileno",
        "slots": [
            {
                "id": "futbol",
                "n": 1,
                "criterio": "Fútbol chileno: campeonato nacional, clubes chilenos, selección chilena (La Roja), mercado de pases, ANFP.",
                "keywords": ["colo-colo", "colo colo", "universidad de chile", "la u ", "católica",
                             "la roja", "anfp", "primera división", "liga de primera", "selección chilena",
                             "cobreloa", "palestino", "audax", "huachipato", "everton", "o'higgins",
                             "ñublense", "unión española", "cobresal", "coquimbo", "iquique", "deportes"],
                "require": True,
                "feeds": [
                    {"url": LATERCERA.format("el-deportivo"), "lang": "es"},
                    {"url": gn('"fútbol chileno" OR "Liga de Primera" OR "La Roja" OR "Colo Colo" OR "Universidad de Chile" OR "Universidad Católica"'), "lang": "es", "peso": 1.1},
                    {"url": gn("ANFP OR \"Primera División\" Chile fútbol"), "lang": "es"},
                ],
            },
        ],
    },
]

TOTAL = sum(s["n"] for sec in SECTIONS for s in sec["slots"]) + 5  # + 3 cápsulas de cultura + física + filosofía
