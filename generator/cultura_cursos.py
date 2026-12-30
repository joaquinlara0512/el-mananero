"""Las tres cápsulas diarias de la sección Cultura: Literatura, Cultura general y Cultura de Chile.

Cada una avanza por su propio temario, un tema por día, en formato breve.
Fuentes: Wikipedia en español SIEMPRE contrastada con al menos una fuente confiable; un tema sin
fuente de contraste no se publica. Fuentes de contraste:
- Cultura de Chile: Memoria Chilena (Biblioteca Nacional de Chile) y Encyclopaedia Britannica.
- Literatura: Encyclopaedia Britannica y Biblioteca Virtual Miguel de Cervantes.
- Cultura general: Encyclopaedia Britannica e Historia National Geographic.
Las direcciones exactas se localizan una vez con `python -m generator.resolver_fuentes` y quedan
guardadas en generator/fuentes_cultura.json.

Verificar fuentes:   python -m generator.cursos --verificar literatura
Lección de muestra:  python -m generator.cursos --demo cultura_chile 1
"""
import json
from pathlib import Path
from urllib.parse import quote

_MAPA = Path(__file__).with_name("fuentes_cultura.json")
FUENTES = json.loads(_MAPA.read_text(encoding="utf-8")) if _MAPA.exists() else {}


def W(consulta: str) -> str:
    """Marca de búsqueda: se reemplaza por las páginas localizadas para ese tema."""
    return "buscar:" + consulta


def wiki(titulo: str) -> str:
    return "https://es.wikipedia.org/wiki/" + quote(titulo.replace(" ", "_"))


NOMBRES = {"es.wikipedia.org": "Wikipedia en español", "britannica.com": "Encyclopaedia Britannica", "memoriachilena.gob.cl": "Memoria Chilena",
           "cervantesvirtual.com": "Biblioteca Virtual Miguel de Cervantes",
           "historia.nationalgeographic.com.es": "Historia National Geographic"}

# Dónde buscar cada curso, en orden de preferencia.
SITIOS = {
    "literatura": ["britannica.com", "cervantesvirtual.com"],
    "cultura_general": ["britannica.com", "historia.nationalgeographic.com.es"],
    "cultura_chile": ["memoriachilena.gob.cl", "britannica.com"],
}

FORMATO = (
    "Lector: profesional culto y curioso. La pieza debe ser BREVE, CLARA E INTUITIVA: frases "
    "cortas, palabras sencillas, sin jerga. Escribe como se lo contarías a un amigo inteligente: "
    "natural y directo, sin frases rebuscadas ni adjetivos de relleno.\n"
    "VERIFICACIÓN: Wikipedia (si viene) sirve solo de apoyo. Cada dato que escribas (fechas, "
    "nombres, cifras, obras, hechos) debe estar respaldado por una fuente que NO sea Wikipedia. "
    "Si un dato aparece solo en Wikipedia o las fuentes discrepan, omítelo.\n\n"
    "Devuelve JSON con:\n"
    '- "titular": atractivo y concreto, puede ser una pregunta (máx. 75 caracteres).\n'
    '- "frase": la idea central en una sola frase (máx. 140 caracteres).\n'
    '- "cuerpo": exactamente 3 párrafos muy breves, de 2 frases cortas cada uno (100–150 '
    "palabras en total): qué es o quién fue, lo esencial que hay que saber, y por qué importa o "
    "qué dejó.\n"
)

# ---------------------------------------------------------------- Literatura
LIT_AMBITOS = ["Antigüedad", "Edad Media", "Renacimiento y Siglo de Oro", "Siglos XVIII y XIX",
               "Siglo XX", "Literatura latinoamericana", "Géneros y movimientos"]
LIT = [(0, t, [W(w)]) for t, w in [
    ("La epopeya de Gilgamesh: la primera gran historia", "Poema de Gilgamesh"),
    ("La Ilíada: la ira de Aquiles", "Ilíada"),
    ("La Odisea: el largo regreso a casa", "Odisea"),
    ("Safo: la poeta de la isla de Lesbos", "Safo"),
    ("Sófocles y la tragedia de Edipo", "Edipo rey"),
    ("La Eneida: el poema fundador de Roma", "Eneida"),
    ("Las metamorfosis de Ovidio", "Las metamorfosis"),
]] + [(1, t, [W(w)]) for t, w in [
    ("Las mil y una noches: contar para sobrevivir", "Las mil y una noches"),
    ("El Cantar de mio Cid", "Cantar de mio Cid"),
    ("La Divina comedia: un viaje al más allá", "Divina comedia"),
    ("El Decamerón de Boccaccio", "Decamerón"),
    ("Los cuentos de Canterbury", "Los cuentos de Canterbury"),
    ("Las Coplas de Jorge Manrique", "Coplas por la muerte de su padre"),
]] + [(2, t, [W(w)]) for t, w in [
    ("La Celestina", "La Celestina"),
    ("El Lazarillo de Tormes: nace la novela picaresca", "Lazarillo de Tormes"),
    ("Montaigne y la invención del ensayo", "Michel de Montaigne"),
    ("Don Quijote de la Mancha", "Don Quijote de la Mancha"),
    ("Shakespeare: el teatro de todas las pasiones", "William Shakespeare"),
    ("Hamlet: ser o no ser", "Hamlet"),
    ("Lope de Vega, el Fénix de los ingenios", "Lope de Vega"),
    ("La vida es sueño, de Calderón de la Barca", "La vida es sueño"),
    ("Sor Juana Inés de la Cruz", "Juana Inés de la Cruz"),
]] + [(3, t, [W(w)]) for t, w in [
    ("Cándido, de Voltaire", "Cándido, o el optimismo"),
    ("Fausto, de Goethe", "Fausto (Goethe)"),
    ("Jane Austen y Orgullo y prejuicio", "Orgullo y prejuicio"),
    ("Frankenstein, de Mary Shelley", "Frankenstein o el moderno Prometeo"),
    ("Edgar Allan Poe y el cuento moderno", "Edgar Allan Poe"),
    ("Los miserables, de Victor Hugo", "Los miserables"),
    ("Madame Bovary, de Flaubert", "Madame Bovary"),
    ("Dickens y la novela social", "Charles Dickens"),
    ("Crimen y castigo, de Dostoievski", "Crimen y castigo"),
    ("Guerra y paz, de Tolstói", "Guerra y paz"),
    ("Benito Pérez Galdós", "Benito Pérez Galdós"),
]] + [(4, t, [W(w)]) for t, w in [
    ("La metamorfosis, de Kafka", "La metamorfosis"),
    ("Proust y En busca del tiempo perdido", "En busca del tiempo perdido"),
    ("Ulises, de James Joyce", "Ulises (novela)"),
    ("Virginia Woolf", "Virginia Woolf"),
    ("Antonio Machado", "Antonio Machado"),
    ("Federico García Lorca", "Federico García Lorca"),
    ("1984, de George Orwell", "1984 (novela)"),
    ("El extranjero, de Camus", "El extranjero"),
    ("Esperando a Godot, de Beckett", "Esperando a Godot"),
    ("Clarice Lispector", "Clarice Lispector"),
]] + [(5, t, [W(w)]) for t, w in [
    ("Rubén Darío y el modernismo", "Rubén Darío"),
    ("Jorge Luis Borges", "Jorge Luis Borges"),
    ("Pedro Páramo, de Juan Rulfo", "Pedro Páramo"),
    ("Julio Cortázar y Rayuela", "Julio Cortázar"),
    ("Cien años de soledad", "Cien años de soledad"),
    ("Octavio Paz", "Octavio Paz"),
    ("Mario Vargas Llosa", "Mario Vargas Llosa"),
    ("Carlos Fuentes", "Carlos Fuentes"),
]] + [(6, t, [W(w)]) for t, w in [
    ("El soneto", "Soneto"),
    ("El haiku", "Haiku"),
    ("El romanticismo", "Romanticismo"),
    ("El realismo literario", "Realismo literario"),
    ("La Generación del 27", "Generación del 27"),
    ("El boom latinoamericano", "Boom latinoamericano"),
    ("El realismo mágico", "Realismo mágico"),
    ("La distopía", "Distopía"),
]]

# ---------------------------------------------------------------- Cultura general
CG_AMBITOS = ["Civilizaciones", "Historia", "Arte", "Música", "Mitos y religiones", "Ciencia e ideas"]
CG = [(0, t, [W(w)]) for t, w in [
    ("Mesopotamia y la invención de la escritura", "Escritura cuneiforme"),
    ("Las pirámides de Guiza", "Pirámides de Guiza"),
    ("La democracia ateniense", "Democracia ateniense"),
    ("El Imperio romano", "Imperio romano"),
    ("La Gran Muralla china", "Gran Muralla china"),
    ("La cultura maya", "Cultura maya"),
    ("El Imperio incaico", "Imperio incaico"),
    ("Machu Picchu", "Machu Picchu"),
    ("El Imperio mongol", "Imperio mongol"),
    ("La Ruta de la Seda", "Ruta de la Seda"),
]] + [(1, t, [W(w)]) for t, w in [
    ("La imprenta de Gutenberg", "Imprenta"),
    ("El Renacimiento", "Renacimiento"),
    ("La Ilustración", "Ilustración"),
    ("La Revolución francesa", "Revolución francesa"),
    ("La Revolución industrial", "Revolución Industrial"),
    ("La Primera Guerra Mundial", "Primera Guerra Mundial"),
    ("La Segunda Guerra Mundial", "Segunda Guerra Mundial"),
    ("La Declaración Universal de los Derechos Humanos", "Declaración Universal de los Derechos Humanos"),
    ("La Guerra Fría", "Guerra Fría"),
    ("La caída del Muro de Berlín", "Caída del Muro de Berlín"),
]] + [(2, t, [W(w)]) for t, w in [
    ("Las pinturas rupestres de Altamira", "Cueva de Altamira"),
    ("El Partenón", "Partenón"),
    ("Leonardo da Vinci", "Leonardo da Vinci"),
    ("La Capilla Sixtina", "Capilla Sixtina"),
    ("Las Meninas, de Velázquez", "Las meninas"),
    ("Rembrandt", "Rembrandt"),
    ("El impresionismo", "Impresionismo"),
    ("Vincent van Gogh", "Vincent van Gogh"),
    ("El Guernica, de Picasso", "Guernica (cuadro)"),
    ("Frida Kahlo", "Frida Kahlo"),
]] + [(3, t, [W(w)]) for t, w in [
    ("Johann Sebastian Bach", "Johann Sebastian Bach"),
    ("Wolfgang Amadeus Mozart", "Wolfgang Amadeus Mozart"),
    ("Ludwig van Beethoven", "Ludwig van Beethoven"),
    ("La ópera", "Ópera"),
    ("El tango", "Tango"),
    ("El jazz", "Jazz"),
    ("The Beatles", "The Beatles"),
]] + [(4, t, [W(w)]) for t, w in [
    ("La mitología griega", "Mitología griega"),
    ("La mitología nórdica", "Mitología nórdica"),
    ("El Popol Vuh", "Popol Vuh"),
    ("El budismo", "Budismo"),
    ("Las grandes religiones monoteístas", "Religiones abrahámicas"),
]] + [(5, t, [W(w)]) for t, w in [
    ("Copérnico y el Sol en el centro", "Nicolás Copérnico"),
    ("Galileo Galilei", "Galileo Galilei"),
    ("Isaac Newton", "Isaac Newton"),
    ("Darwin y El origen de las especies", "El origen de las especies"),
    ("Marie Curie", "Marie Curie"),
    ("Fleming y la penicilina", "Penicilina"),
    ("La llegada a la Luna", "Apolo 11"),
    ("Internet", "Internet"),
]]

# ---------------------------------------------------------------- Cultura de Chile
CL_AMBITOS = ["Pueblos originarios", "Historia", "Literatura chilena", "Música", "Artes visuales",
              "Tradiciones", "Patrimonio y territorio"]
CL = [(0, t, [W(w)]) for t, w in [
    ("Los chinchorro: las momias más antiguas del mundo", "Cultura chinchorro"),
    ("El pueblo mapuche", "Mapuches"),
    ("Rapa Nui y los moáis", "Moái"),
    ("El pueblo aimara", "Aimaras"),
    ("Los diaguitas", "Diaguitas"),
    ("Los selk'nam", "Selknam"),
    ("Los kawésqar, nómades del mar", "Kawésqar"),
]] + [(1, t, [W(w)]) for t, w in [
    ("La fundación de Santiago", "Fundación de Santiago"),
    ("Lautaro", "Lautaro"),
    ("La Independencia de Chile", "Independencia de Chile"),
    ("Bernardo O'Higgins", "Bernardo O'Higgins"),
    ("Andrés Bello", "Andrés Bello"),
    ("La época del salitre", "Ciclo del salitre"),
    ("La Guerra del Pacífico", "Guerra del Pacífico"),
]] + [(2, t, [W(w)]) for t, w in [
    ("Gabriela Mistral", "Gabriela Mistral"),
    ("Pablo Neruda", "Pablo Neruda"),
    ("Vicente Huidobro y el creacionismo", "Vicente Huidobro"),
    ("María Luisa Bombal", "María Luisa Bombal"),
    ("Nicanor Parra y la antipoesía", "Nicanor Parra"),
    ("José Donoso", "José Donoso"),
    ("Isabel Allende", "Isabel Allende"),
    ("Roberto Bolaño", "Roberto Bolaño"),
    ("Raúl Zurita", "Raúl Zurita"),
]] + [(3, t, [W(w)]) for t, w in [
    ("Violeta Parra", "Violeta Parra"),
    ("Víctor Jara", "Víctor Jara"),
    ("La Nueva Canción Chilena", "Nueva Canción Chilena"),
    ("Los Jaivas", "Los Jaivas"),
    ("Claudio Arrau", "Claudio Arrau"),
    ("La cueca", "Cueca"),
]] + [(4, t, [W(w)]) for t, w in [
    ("Roberto Matta", "Roberto Matta"),
    ("Claudio Bravo", "Claudio Bravo Camus"),
    ("El Museo Nacional de Bellas Artes", "Museo Nacional de Bellas Artes (Chile)"),
    ("Raúl Ruiz y el cine chileno", "Raúl Ruiz"),
    ("La pérgola de las flores", "La pérgola de las flores"),
]] + [(5, t, [W(w)]) for t, w in [
    ("Las Fiestas Patrias", "Fiestas Patrias de Chile"),
    ("La Fiesta de La Tirana", "Fiesta de La Tirana"),
    ("La mitología chilota", "Mitología chilota"),
    ("El huaso chileno", "Huaso"),
    ("La cocina chilena", "Gastronomía de Chile"),
]] + [(6, t, [W(w)]) for t, w in [
    ("Las iglesias de Chiloé", "Iglesias de Chiloé"),
    ("El barrio histórico de Valparaíso", "Barrio histórico de Valparaíso"),
    ("Las salitreras Humberstone y Santa Laura", "Oficinas salitreras Humberstone y Santa Laura"),
    ("El campamento Sewell", "Campamento Sewell"),
    ("El desierto de Atacama", "Desierto de Atacama"),
    ("Los observatorios del norte: ALMA", "Atacama Large Millimeter Array"),
    ("Torres del Paine", "Parque nacional Torres del Paine"),
]]

_BASE = {"seccion": "cultura", "nombres": NOMBRES}

LITERATURA = dict(_BASE, id="literatura", nombre="Cultura", etiqueta="Literatura", ambitos=LIT_AMBITOS,
                  temario=LIT, caja="Por dónde empezar", final="Para recordar", instrucciones=FORMATO + (
                      '- "caja": una recomendación concreta para acercarse a la obra o al autor (qué leer '
                      "primero, un pasaje, una edición), en 1–2 frases.\n"
                      '- "final": la idea a retener, en una frase.'))
CULTURA_GENERAL = dict(_BASE, id="cultura_general", nombre="Cultura", etiqueta="Cultura general",
                       ambitos=CG_AMBITOS, temario=CG, caja="Un dato curioso", final="Para recordar",
                       instrucciones=FORMATO + (
                           '- "caja": un dato curioso y verificable en las fuentes, en 1–2 frases.\n'
                           '- "final": la idea a retener, en una frase.'))
CULTURA_CHILE = dict(_BASE, id="cultura_chile", nombre="Cultura", etiqueta="Cultura de Chile",
                     ambitos=CL_AMBITOS, temario=CL, caja="Un dato curioso", final="Para recordar",
                     instrucciones=FORMATO + (
                         '- "caja": un dato curioso y verificable en las fuentes, en 1–2 frases.\n'
                         '- "final": la idea a retener, en una frase.'))
CURSOS = [LITERATURA, CULTURA_GENERAL, CULTURA_CHILE]

# Reemplaza las marcas de búsqueda por las páginas ya localizadas (o deja la lista vacía).
for _c in CURSOS:
    # Cada tema: sus fuentes confiables primero y Wikipedia como apoyo. Solo entran los temas con
    # al menos una fuente de contraste localizada y verificada.
    _c["temario"] = [(a, t, [u for q in qs for u in FUENTES[q]] + [wiki(q) for q in qs])
                     for a, t, qs in ((a, t, [q.removeprefix("buscar:") for q in urls]) for a, t, urls in _c["temario"])
                     if all(FUENTES.get(q) for q in qs)]
    _c["consultas"] = {t: [q.removeprefix("buscar:") for q in urls] for _, t, urls in
                       {"literatura": LIT, "cultura_general": CG, "cultura_chile": CL}[_c["id"]]}

