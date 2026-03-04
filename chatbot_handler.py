"""
Chatbot Handler - Lógica central del chatbot.
Procesa los mensajes entrantes y coordina el flujo de conversación.
Gobernación del Valle del Cauca - Orientación Vocacional.
"""

import logging

from services.whatsapp_service import (
    send_message,
    send_interactive_list,
    send_interactive_buttons,
)
from services.conversation_state import get_state, update_state, reset_state
from services.questions import (
    get_question,
    get_total_questions,
    format_answers_summary,
)
from services.ai_recommendation import generate_recommendation
from services.firebase_service import save_user, save_data_consent, save_session_result
from services.usage_limiter import (
    check_message_limit,
    check_ai_limit,
    increment_message_count,
    increment_ai_count,
)

logger = logging.getLogger(__name__)


def handle_message(message_data: dict) -> None:
    """
    Punto de entrada principal: recibe un mensaje y decide qué hacer.
    """
    phone = message_data["from"]
    text = message_data.get("text", "").strip()
    button_id = message_data.get("button_id")
    list_id = message_data.get("list_id")

    # ─── Control de uso diario ────────────────────────
    if not check_message_limit():
        send_message(
            phone,
            "⚠️ El servicio ha alcanzado el límite de uso del día.\n\n"
            "Por favor, inténtalo mañana. ¡Gracias por tu comprensión! 🙏"
        )
        return
    increment_message_count()

    state = get_state(phone)
    step = state["step"]

    logger.info(f"[{phone}] Step: {step} | Texto: {text} | Button: {button_id} | List: {list_id}")

    # Comandos globales
    if text.lower() in ["reiniciar", "reset", "volver a empezar", "hola", "hi", "inicio", "menu"]:
        reset_state(phone)
        _send_welcome(phone)
        update_state(phone, step="awaiting_name")
        return

    # Router de pasos
    if step == "welcome":
        _send_welcome(phone)
        update_state(phone, step="awaiting_name")

    elif step == "awaiting_name":
        _handle_name(phone, text)

    elif step == "awaiting_data_consent":
        _handle_data_consent(phone, text, button_id)

    elif step == "awaiting_start":
        if button_id == "btn_start" or text.lower() in ["si", "sí", "empezar", "comenzar"]:
            update_state(phone, step="questions", current_question=0)
            _send_question(phone, 0)
        else:
            send_message(
                phone,
                "Por favor presiona el botón *¡Empezar!* para comenzar el test de orientación vocacional."
            )

    elif step == "questions":
        _handle_question_answer(phone, state, text, list_id)

    elif step == "confirming":
        if button_id == "btn_confirm_yes" or text.lower() in ["si", "sí"]:
            _generate_and_send_recommendation(phone, state)
        elif button_id == "btn_confirm_no" or text.lower() in ["no"]:
            update_state(phone, step="questions", current_question=0, answers={})
            send_message(phone, "🔄 ¡Sin problema! Empecemos de nuevo con las preguntas.")
            _send_question(phone, 0)
        else:
            send_message(phone, "Por favor, selecciona *Sí* para ver tus resultados o *No* para repetir el test.")

    elif step == "finished":
        _handle_post_recommendation(phone, text, button_id)

    else:
        # Estado desconocido, reiniciar
        reset_state(phone)
        _send_welcome(phone)


def _send_welcome(phone: str) -> None:
    """Envía el mensaje de bienvenida de la Gobernación."""
    welcome_text = (
        "👋 ¡Hola! Soy *Dilian Toro*, gobernadora del Valle del Cauca.\n\n"
        "Quiero ayudarte a descubrir tu vocación y orientarte hacia la carrera universitaria "
        "que mejor se adapte a tus intereses y habilidades.\n\n"
        "Para comenzar, *¿cuál es tu nombre?* ✍️"
    )
    send_message(phone, welcome_text)


def _handle_name(phone: str, text: str) -> None:
    """Recibe el nombre del usuario y pide autorización de datos."""
    if not text or len(text.strip()) < 2:
        send_message(phone, "Por favor, escríbeme tu nombre para continuar. ✍️")
        return

    name = text.strip().title()
    update_state(phone, name=name, step="awaiting_data_consent")

    # Guardar usuario en Firebase
    save_user(phone, name)

    consent_text = (
        f"¡Mucho gusto, *{name}*! 😊\n\n"
        "Antes de continuar, necesito tu autorización para el tratamiento de datos personales "
        "de acuerdo con la Ley 1581 de 2012.\n\n"
        "📋 Tus datos serán utilizados únicamente con fines de orientación vocacional "
        "por la *Gobernación del Valle del Cauca*.\n\n"
        "¿Autorizas el tratamiento de tus datos?"
    )
    send_interactive_buttons(
        phone,
        consent_text,
        [
            {"id": "btn_consent_yes", "title": "Sí, autorizo ✅"},
            {"id": "btn_consent_no", "title": "No autorizo ❌"},
        ],
    )


def _handle_data_consent(phone: str, text: str, button_id: str | None) -> None:
    """Procesa la autorización de datos del usuario."""
    if button_id == "btn_consent_yes" or text.lower() in ["si", "sí", "autorizo"]:
        state = get_state(phone)
        name = state.get("name", "")
        update_state(phone, step="awaiting_start")

        # Guardar consentimiento en Firebase
        save_data_consent(phone, True)

        start_text = (
            f"¡Perfecto, *{name}*! Gracias por tu autorización. 🙏\n\n"
            "Ahora te haré *6 preguntas rápidas* sobre tus intereses, habilidades y preferencias. "
            "Al final, usaré inteligencia artificial para recomendarte las mejores carreras "
            "universitarias para ti.\n\n"
            "⏱️ Solo tomará unos 2 minutos.\n\n"
            "¿Listo para comenzar?"
        )
        send_interactive_buttons(
            phone,
            start_text,
            [
                {"id": "btn_start", "title": "¡Empezar! 🚀"},
            ],
        )

    elif button_id == "btn_consent_no" or text.lower() in ["no"]:
        # Guardar rechazo de consentimiento en Firebase
        save_data_consent(phone, False)

        send_message(
            phone,
            "Entendemos tu decisión. 🙏\n\n"
            "Sin la autorización de datos no podemos continuar con el proceso de orientación vocacional.\n\n"
            "Si cambias de opinión, escríbenos *hola* en cualquier momento. ¡Hasta pronto!"
        )
        reset_state(phone)
    else:
        send_message(phone, "Por favor, selecciona *Sí, autorizo* o *No autorizo* para continuar.")


def _send_question(phone: str, question_index: int) -> None:
    """Envía la pregunta correspondiente al índice dado."""
    question = get_question(question_index)
    if question is None:
        # No debería pasar, pero por seguridad
        send_message(phone, "Ha ocurrido un error. Escribe *reiniciar* para volver a empezar.")
        return

    sections = [
        {
            "title": "Opciones",
            "rows": [
                {
                    "id": opt["id"],
                    "title": opt["title"][:24],
                    "description": opt.get("description", "")[:72],
                }
                for opt in question["options"]
            ],
        }
    ]

    send_interactive_list(
        phone,
        question["text"],
        question.get("button_text", "Elegir"),
        sections,
    )


def _handle_question_answer(phone: str, state: dict, text: str, list_id: str | None) -> None:
    """Procesa la respuesta a una pregunta del cuestionario."""
    current_q = state["current_question"]
    question = get_question(current_q)

    if question is None:
        send_message(phone, "Ha ocurrido un error. Escribe *reiniciar* para volver a empezar.")
        return

    # Determinar la respuesta seleccionada
    selected_id = list_id
    if not selected_id:
        # Intentar mapear texto libre a una opción
        text_lower = text.lower()
        for opt in question["options"]:
            if opt["title"].lower() in text_lower or text_lower in opt["title"].lower():
                selected_id = opt["id"]
                break

    if not selected_id:
        send_message(
            phone,
            f"🤔 No entendí tu respuesta. Por favor selecciona una opción de la lista."
        )
        _send_question(phone, current_q)
        return

    # Guardar respuesta
    answers = state["answers"]
    answers[question["key"]] = selected_id
    next_q = current_q + 1

    if next_q < get_total_questions():
        # Siguiente pregunta
        update_state(phone, answers=answers, current_question=next_q)
        _send_question(phone, next_q)
    else:
        # Todas las preguntas respondidas → confirmar
        update_state(phone, answers=answers, step="confirming")
        _send_confirmation(phone, answers)


def _send_confirmation(phone: str, answers: dict) -> None:
    """Envía resumen y pide confirmación antes de generar recomendación."""
    summary = format_answers_summary(answers)
    confirm_text = (
        "✅ *¡Has completado todas las preguntas!*\n\n"
        f"📊 *Tus respuestas:*\n{summary}\n\n"
        "¿Deseas ver tu recomendación personalizada de carreras?"
    )
    send_interactive_buttons(
        phone,
        confirm_text,
        [
            {"id": "btn_confirm_yes", "title": "Sí, ver resultados"},
            {"id": "btn_confirm_no", "title": "No, repetir test"},
        ],
    )


def _generate_and_send_recommendation(phone: str, state: dict) -> None:
    """Genera la recomendación con IA y la envía al usuario."""
    # Verificar límite de IA antes de llamar a OpenAI
    if not check_ai_limit():
        send_message(
            phone,
            "⚠️ Lo sentimos, hemos alcanzado el límite diario de recomendaciones con IA.\n\n"
            "Por favor, inténtalo mañana. Tus respuestas quedaron guardadas. 🙏"
        )
        return

    send_message(phone, "🤖 *Analizando tus respuestas con inteligencia artificial...*\n\nEsto tomará unos segundos ⏳")

    answers_summary = format_answers_summary(state["answers"])
    recommendation = generate_recommendation(answers_summary)

    # Registrar el uso de IA
    increment_ai_count()

    # WhatsApp tiene límite de ~4096 chars, dividir si es necesario
    if len(recommendation) > 4000:
        parts = _split_message(recommendation, 4000)
        for part in parts:
            send_message(phone, part)
    else:
        send_message(phone, recommendation)

    # Guardar sesión completa en Firebase
    save_session_result(phone, state["answers"], recommendation)

    # Enviar opciones post-recomendación
    update_state(phone, step="finished", recommendation_given=True)

    send_interactive_buttons(
        phone,
        "💡 ¿Qué te gustaría hacer ahora?",
        [
            {"id": "btn_retry", "title": "Repetir test"},
            {"id": "btn_info", "title": "Más información"},
        ],
    )


def _handle_post_recommendation(phone: str, text: str, button_id: str | None) -> None:
    """Maneja interacciones después de dar la recomendación."""
    if button_id == "btn_retry" or text.lower() in ["repetir", "otra vez", "reiniciar", "hola"]:
        reset_state(phone)
        _send_welcome(phone)
    elif button_id == "btn_info" or text.lower() in ["info", "información", "más"]:
        send_message(
            phone,
            "📖 *¿Quieres saber más?*\n\n"
            "Te recomendamos:\n"
            "1️⃣ Investigar los planes de estudio en las universidades del Valle del Cauca\n"
            "2️⃣ Hablar con profesionales que ya ejercen esas carreras\n"
            "3️⃣ Visitar las facultades en jornadas de puertas abiertas\n"
            "4️⃣ Realizar prácticas o voluntariados en áreas relacionadas\n\n"
            "Si quieres volver a hacer el test, escribe *reiniciar* 🔄"
        )
    else:
        send_message(
            phone,
            "¡Gracias por usar el servicio de orientación vocacional de la "
            "*Gobernación del Valle del Cauca*! 🎓\n"
            "Si quieres hacer el test de nuevo, escribe *reiniciar*."
        )


def _split_message(text: str, max_length: int) -> list[str]:
    """Divide un mensaje largo en partes respetando saltos de línea."""
    parts = []
    while len(text) > max_length:
        split_index = text.rfind("\n", 0, max_length)
        if split_index == -1:
            split_index = max_length
        parts.append(text[:split_index])
        text = text[split_index:].lstrip()
    if text:
        parts.append(text)
    return parts
