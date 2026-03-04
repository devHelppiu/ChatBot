"""
Gestor de estado de conversación.
Mantiene el estado de cada usuario (número de teléfono) en memoria.
Para producción, reemplazar con Redis o base de datos.
"""

import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

# Almacenamiento en memoria: {phone_number: ConversationState}
_conversations: dict[str, dict] = {}

# Tiempo máximo de inactividad antes de reiniciar la conversación (minutos)
SESSION_TIMEOUT_MINUTES = 30


def get_state(phone: str) -> dict:
    """Obtiene el estado actual de la conversación de un usuario."""
    state = _conversations.get(phone)

    if state is None:
        return _create_new_state(phone)

    # Verificar timeout de sesión
    last_activity = state.get("last_activity", datetime.now())
    if datetime.now() - last_activity > timedelta(minutes=SESSION_TIMEOUT_MINUTES):
        logger.info(f"Sesión expirada para {phone}, reiniciando.")
        return _create_new_state(phone)

    return state


def update_state(phone: str, **kwargs) -> dict:
    """Actualiza campos específicos del estado de conversación."""
    state = get_state(phone)
    state.update(kwargs)
    state["last_activity"] = datetime.now()
    _conversations[phone] = state
    logger.debug(f"Estado actualizado para {phone}: step={state.get('step')}")
    return state


def reset_state(phone: str) -> dict:
    """Reinicia la conversación de un usuario."""
    return _create_new_state(phone)


def _create_new_state(phone: str) -> dict:
    """Crea un estado de conversación nuevo."""
    state = {
        "phone": phone,
        "step": "welcome",
        "name": "",
        "answers": {},
        "current_question": 0,
        "last_activity": datetime.now(),
        "recommendation_given": False,
    }
    _conversations[phone] = state
    logger.info(f"Nueva conversación creada para {phone}")
    return state
