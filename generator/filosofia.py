"""Sección «Filosofía»: una cápsula diaria, breve y progresiva.

Fuentes: Stanford Encyclopedia of Philosophy e Internet Encyclopedia of Philosophy, dos
enciclopedias académicas escritas y revisadas por especialistas, que se actualizan
periódicamente.

Verificar fuentes:   python -m generator.cursos --verificar filosofia
Lección de muestra:  python -m generator.cursos --demo filosofia 1
"""
SEP = "https://plato.stanford.edu/entries/{}/"
IEP = "https://iep.utm.edu/{}/"

AMBITOS = ["Los orígenes", "Ética", "El conocimiento", "Mente y persona", "Política y sociedad",
           "Existencia y sentido", "Lógica y lenguaje", "Las grandes preguntas"]

TEMARIO = [
    # --- Los orígenes
    (0, "¿Qué es la filosofía? El asombro como punto de partida", [SEP.format("presocratics"), IEP.format("presocra")]),
    (0, "Los presocráticos: la búsqueda del principio de todo", [SEP.format("presocratics"), IEP.format("presocra")]),
    (0, "Heráclito y Parménides: ¿todo cambia o nada cambia?", [SEP.format("heraclitus"), SEP.format("parmenides")]),
    (0, "Sócrates: el valor de saber que no se sabe", [SEP.format("socrates"), IEP.format("socrates")]),
    (0, "Platón y la alegoría de la caverna", [SEP.format("plato"), SEP.format("plato-ethics")]),
    (0, "Aristóteles: la felicidad como florecimiento", [SEP.format("aristotle-ethics"), SEP.format("aristotle")]),
    (0, "El estoicismo: distinguir lo que depende de ti", [SEP.format("stoicism"), IEP.format("stoicism")]),
    (0, "Epicuro: el placer bien entendido", [SEP.format("epicurus"), IEP.format("epicur")]),
    (0, "Buda: el sufrimiento y el camino medio", [SEP.format("buddha"), SEP.format("mind-indian-buddhism")]),
    (0, "Confucio: la virtud en las relaciones", [SEP.format("confucius"), IEP.format("confuciu")]),
    # --- Ética
    (1, "¿Qué hace buena una acción?", [IEP.format("ethics"), SEP.format("consequentialism")]),
    (1, "Utilitarismo: la mayor felicidad para el mayor número", [SEP.format("utilitarianism-history"), SEP.format("consequentialism")]),
    (1, "Kant: actuar por deber", [SEP.format("kant-moral")]),
    (1, "La ética de la virtud: ¿qué haría una buena persona?", [SEP.format("ethics-virtue")]),
    (1, "El dilema del tranvía y el doble efecto", [SEP.format("double-effect")]),
    (1, "¿Es la moral relativa a cada cultura?", [SEP.format("moral-relativism")]),
    (1, "Bioética: decidir sobre la vida y la salud", [IEP.format("bioethics"), SEP.format("informed-consent")]),
    (1, "La ética de la inteligencia artificial", [SEP.format("ethics-ai")]),
    # --- El conocimiento
    (2, "¿Qué significa saber algo?", [SEP.format("knowledge-analysis")]),
    (2, "Descartes: pienso, luego existo", [SEP.format("descartes-epistemology"), SEP.format("descartes")]),
    (2, "Racionalistas y empiristas: ¿razón o experiencia?", [SEP.format("rationalism-empiricism")]),
    (2, "Hume y el problema de la inducción", [SEP.format("induction-problem"), SEP.format("hume")]),
    (2, "Kant: el mundo tal como lo ordenamos", [SEP.format("kant")]),
    (2, "El escepticismo: ¿y si todo fuera un sueño?", [SEP.format("skepticism")]),
    (2, "La navaja de Ockham: preferir lo simple", [SEP.format("simplicity")]),
    (2, "Popper: la ciencia avanza refutando", [SEP.format("popper")]),
    (2, "Kuhn: las revoluciones científicas", [SEP.format("thomas-kuhn")]),
    # --- Mente y persona
    (3, "El problema mente-cuerpo", [SEP.format("dualism")]),
    (3, "La conciencia: el problema difícil", [SEP.format("consciousness")]),
    (3, "¿Pueden pensar las máquinas? Turing y la habitación china", [SEP.format("turing-test"), SEP.format("chinese-room")]),
    (3, "¿Somos libres? El libre albedrío", [SEP.format("freewill")]),
    (3, "La identidad personal y el barco de Teseo", [SEP.format("identity-personal")]),
    (3, "Las emociones: ¿enemigas o aliadas de la razón?", [SEP.format("emotion")]),
    # --- Política y sociedad
    (4, "Hobbes: el miedo y el origen del Estado", [SEP.format("hobbes-moral")]),
    (4, "Locke: derechos naturales y gobierno limitado", [SEP.format("locke-political")]),
    (4, "Rousseau: el contrato social", [SEP.format("rousseau")]),
    (4, "Mill: la libertad y el principio del daño", [SEP.format("mill-moral-political"), SEP.format("liberalism")]),
    (4, "Rawls: el velo de la ignorancia", [SEP.format("original-position"), SEP.format("rawls")]),
    (4, "Marx: el trabajo y la alienación", [SEP.format("marx")]),
    (4, "Hannah Arendt y la banalidad del mal", [SEP.format("arendt")]),
    (4, "¿Por qué la democracia?", [SEP.format("democracy")]),
    # --- Existencia y sentido
    (5, "Kierkegaard: la angustia de elegir", [SEP.format("kierkegaard")]),
    (5, "Nietzsche: la muerte de Dios y la creación de valores", [SEP.format("nietzsche")]),
    (5, "Sartre: condenados a ser libres", [SEP.format("sartre"), SEP.format("existentialism")]),
    (5, "Simone de Beauvoir: no se nace mujer", [SEP.format("beauvoir")]),
    (5, "Camus y el absurdo: imaginar a Sísifo feliz", [SEP.format("camus")]),
    (5, "Heidegger: vivir sabiendo que moriremos", [SEP.format("heidegger")]),
    (5, "¿Tiene sentido la vida?", [SEP.format("life-meaning")]),
    # --- Lógica y lenguaje
    (6, "Razonar bien: deducción e inducción", [SEP.format("logic-classical"), SEP.format("logic-inductive")]),
    (6, "Las falacias más comunes", [SEP.format("fallacies"), IEP.format("fallacy")]),
    (6, "Paradojas: Zenón y el mentiroso", [SEP.format("paradox-zeno"), SEP.format("liar-paradox")]),
    (6, "Wittgenstein: los límites del lenguaje", [SEP.format("wittgenstein")]),
    (6, "¿Qué es la verdad?", [SEP.format("truth")]),
    # --- Las grandes preguntas
    (7, "¿Por qué hay algo en lugar de nada?", [SEP.format("nothingness")]),
    (7, "Los argumentos sobre la existencia de Dios", [SEP.format("cosmological-argument"), SEP.format("ontological-arguments")]),
    (7, "El problema del mal", [SEP.format("evil")]),
    (7, "¿Qué es el tiempo? De San Agustín a hoy", [SEP.format("time"), SEP.format("augustine")]),
    (7, "La muerte: ¿es mala para quien muere?", [SEP.format("death")]),
    (7, "La belleza: ¿está en los ojos de quien mira?", [SEP.format("beauty")]),
    (7, "¿Qué nos hace felices?", [SEP.format("happiness"), SEP.format("well-being")]),
]

NOMBRES = {
    "plato.stanford.edu": "Stanford Encyclopedia of Philosophy",
    "iep.utm.edu": "Internet Encyclopedia of Philosophy",
}

CURSO = {
    "id": "filosofia",
    "nombre": "Filosofía",
    "ambitos": AMBITOS,
    "temario": TEMARIO,
    "nombres": NOMBRES,
    "caja": "Un ejemplo",
    "final": "Para pensar hoy",
    "instrucciones": (
        "Lector: profesional culto, sin formación en filosofía. La pieza debe ser BREVE, CLARA E "
        "INTUITIVA: frases cortas, palabras sencillas, cero jerga (si un término es imprescindible, "
        "explícalo en la misma frase). Escribe como se lo explicarías a un amigo inteligente en un "
        "café: natural y directo, sin frases rebuscadas ni adjetivos de relleno. Rigurosa con las "
        "ideas del autor o la corriente.\n\n"
        "Devuelve JSON con:\n"
        '- "titular": una pregunta sugerente (máx. 70 caracteres).\n'
        '- "frase": la idea central en una sola frase (máx. 140 caracteres).\n'
        '- "cuerpo": exactamente 3 párrafos muy breves, de 2 frases cortas cada uno (100–150 '
        "palabras en total): 1) la pregunta o situación cotidiana, 2) la respuesta del filósofo o "
        "la corriente, 3) por qué sigue importando hoy.\n"
        '- "caja": un ejemplo concreto de la vida diaria que ilustre la idea, en 1–2 frases.\n'
        '- "final": una pregunta breve para reflexionar durante el día.'
    ),
}
