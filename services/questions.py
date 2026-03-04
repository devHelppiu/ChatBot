"""
Flujo de preguntas de orientación vocacional.

Define las preguntas, opciones y la lógica de navegación del cuestionario.
Las preguntas están diseñadas para identificar:
  1. Intereses generales
  2. Habilidades y fortalezas
  3. Materias favoritas
  4. Ambiente de trabajo preferido
  5. Valores y motivaciones profesionales
  6. Tipo de actividades preferidas
"""

# Cada pregunta tiene:
#   - "key": identificador único para almacenar la respuesta
#   - "text": texto de la pregunta
#   - "type": "list" (lista desplegable) o "buttons" (máx. 3 botones)
#   - "options": lista de opciones con id y título
ORIENTATION_QUESTIONS = [
    {
        "key": "intereses",
        "text": (
            "🎯 *Pregunta 1 de 6*\n\n"
            "¿Qué tipo de actividades disfrutas más en tu tiempo libre?\n\n"
            "Selecciona la opción que mejor te represente:"
        ),
        "type": "list",
        "button_text": "Ver opciones",
        "options": [
            {
                "id": "int_tecnologia",
                "title": "Tecnología",
                "description": "Programar, videojuegos, gadgets",
            },
            {
                "id": "int_creatividad",
                "title": "Crear y diseñar",
                "description": "Dibujar, pintar, diseñar, fotografía",
            },
            {
                "id": "int_ayudar",
                "title": "Ayudar a otros",
                "description": "Voluntariado, escuchar, aconsejar",
            },
            {
                "id": "int_negocios",
                "title": "Negocios y liderar",
                "description": "Emprender, organizar, vender",
            },
            {
                "id": "int_naturaleza",
                "title": "Naturaleza y ciencia",
                "description": "Explorar, experimentar, medio ambiente",
            },
            {
                "id": "int_lectura",
                "title": "Leer e investigar",
                "description": "Libros, documentales, análisis",
            },
        ],
    },
    {
        "key": "materias",
        "text": (
            "📚 *Pregunta 2 de 6*\n\n"
            "¿Cuáles son las materias que más te gustan o en las que mejor te va?\n\n"
            "Elige la que más te identifique:"
        ),
        "type": "list",
        "button_text": "Ver materias",
        "options": [
            {
                "id": "mat_matematicas",
                "title": "Matemáticas",
                "description": "Cálculo, álgebra, estadística",
            },
            {
                "id": "mat_ciencias",
                "title": "Ciencias Naturales",
                "description": "Biología, química, física",
            },
            {
                "id": "mat_lenguaje",
                "title": "Lenguaje y Literatura",
                "description": "Escritura, lectura, comunicación",
            },
            {
                "id": "mat_arte",
                "title": "Arte y expresión",
                "description": "Dibujo, música, teatro",
            },
            {
                "id": "mat_sociales",
                "title": "Ciencias Sociales",
                "description": "Historia, filosofía, geografía",
            },
            {
                "id": "mat_informatica",
                "title": "Informática",
                "description": "Computación, programación, tecnología",
            },
        ],
    },
    {
        "key": "habilidades",
        "text": (
            "💪 *Pregunta 3 de 6*\n\n"
            "¿Cómo te describirías a ti mismo? Elige la característica principal:"
        ),
        "type": "list",
        "button_text": "Ver opciones",
        "options": [
            {
                "id": "hab_analitico",
                "title": "Analítico",
                "description": "Me gusta resolver problemas con lógica",
            },
            {
                "id": "hab_creativo",
                "title": "Creativo",
                "description": "Se me ocurren ideas originales",
            },
            {
                "id": "hab_social",
                "title": "Social",
                "description": "Me llevo bien con todos, soy comunicativo",
            },
            {
                "id": "hab_practico",
                "title": "Práctico",
                "description": "Prefiero hacer cosas con las manos",
            },
            {
                "id": "hab_investigador",
                "title": "Investigador",
                "description": "Me gusta descubrir cómo funcionan las cosas",
            },
            {
                "id": "hab_lider",
                "title": "Líder",
                "description": "Me gusta organizar y dirigir equipos",
            },
        ],
    },
    {
        "key": "ambiente",
        "text": (
            "🏢 *Pregunta 4 de 6*\n\n"
            "¿En qué tipo de ambiente te gustaría trabajar en el futuro?"
        ),
        "type": "list",
        "button_text": "Ver ambientes",
        "options": [
            {
                "id": "amb_oficina",
                "title": "Oficina / Remoto",
                "description": "Computadora, escritorio, corporativo",
            },
            {
                "id": "amb_campo",
                "title": "Al aire libre",
                "description": "Campo, naturaleza, exteriores",
            },
            {
                "id": "amb_salud",
                "title": "Hospital / Clínica",
                "description": "Atención a pacientes, salud",
            },
            {
                "id": "amb_lab",
                "title": "Laboratorio",
                "description": "Investigación, experimentos",
            },
            {
                "id": "amb_creativo",
                "title": "Estudio creativo",
                "description": "Diseño, arte, producción",
            },
            {
                "id": "amb_empresa",
                "title": "Mi propia empresa",
                "description": "Emprendimiento, independencia",
            },
        ],
    },
    {
        "key": "valores",
        "text": (
            "⭐ *Pregunta 5 de 6*\n\n"
            "¿Qué es lo MÁS importante para ti en tu futura carrera profesional?"
        ),
        "type": "list",
        "button_text": "Ver valores",
        "options": [
            {
                "id": "val_salario",
                "title": "Buen salario",
                "description": "Estabilidad económica y buenos ingresos",
            },
            {
                "id": "val_ayudar",
                "title": "Ayudar a la sociedad",
                "description": "Impacto social, hacer el bien",
            },
            {
                "id": "val_creatividad",
                "title": "Expresar creatividad",
                "description": "Libertad creativa, innovación",
            },
            {
                "id": "val_estabilidad",
                "title": "Estabilidad laboral",
                "description": "Seguridad en el empleo",
            },
            {
                "id": "val_innovacion",
                "title": "Innovar y crear",
                "description": "Estar a la vanguardia, tecnología",
            },
            {
                "id": "val_independencia",
                "title": "Ser independiente",
                "description": "Trabajar por mi cuenta, emprender",
            },
        ],
    },
    {
        "key": "actividad_ideal",
        "text": (
            "🔧 *Pregunta 6 de 6 (última!)*\n\n"
            "Si tuvieras que elegir UNA de estas actividades para hacer todo el día, ¿cuál sería?"
        ),
        "type": "list",
        "button_text": "Ver actividades",
        "options": [
            {
                "id": "act_programar",
                "title": "Programar / Computador",
                "description": "Crear software, analizar datos",
            },
            {
                "id": "act_disenar",
                "title": "Diseñar / Crear arte",
                "description": "Dibujar, diseñar, crear visualmente",
            },
            {
                "id": "act_cuidar",
                "title": "Cuidar personas",
                "description": "Atender, curar, acompañar",
            },
            {
                "id": "act_construir",
                "title": "Construir / Armar",
                "description": "Proyectos físicos, maquetas, obras",
            },
            {
                "id": "act_negociar",
                "title": "Negociar / Convencer",
                "description": "Ventas, presentaciones, liderar",
            },
            {
                "id": "act_investigar",
                "title": "Investigar / Descubrir",
                "description": "Leer, experimentar, analizar",
            },
        ],
    },
]


def get_question(index: int) -> dict | None:
    """Retorna la pregunta en el índice dado, o None si se acabaron las preguntas."""
    if 0 <= index < len(ORIENTATION_QUESTIONS):
        return ORIENTATION_QUESTIONS[index]
    return None


def get_total_questions() -> int:
    """Retorna el número total de preguntas."""
    return len(ORIENTATION_QUESTIONS)


def format_answers_summary(answers: dict) -> str:
    """
    Genera un resumen legible de las respuestas del usuario.
    Usado para enviar al modelo de IA.
    """
    question_map = {q["key"]: q for q in ORIENTATION_QUESTIONS}
    lines = []

    for key, answer_id in answers.items():
        question = question_map.get(key)
        if not question:
            continue
        # Buscar el título de la opción seleccionada
        option_title = answer_id
        for opt in question["options"]:
            if opt["id"] == answer_id:
                option_title = f"{opt['title']} - {opt.get('description', '')}"
                break
        lines.append(f"• {question['text'].split(chr(10))[0].strip()}: {option_title}")

    return "\n".join(lines)
