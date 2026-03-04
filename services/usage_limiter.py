"""
Usage Limiter - Control de uso y costos del chatbot.
Rastrea las llamadas a OpenAI (lo más costoso) en Firestore
y bloquea el servicio cuando se alcanzan los límites diarios/mensuales.
"""

import logging
from datetime import datetime, timezone

from config import Config

logger = logging.getLogger(__name__)

# ─── Límites configurables ────────────────────────────────
# Llamadas a OpenAI (lo más costoso: ~$0.01-0.03 por recomendación con gpt-4o-mini)
DAILY_AI_LIMIT = int(Config.DAILY_AI_LIMIT)      # Máx. recomendaciones por día
MONTHLY_AI_LIMIT = int(Config.MONTHLY_AI_LIMIT)   # Máx. recomendaciones por mes

# Mensajes totales procesados (protege Cloud Functions compute)
DAILY_MSG_LIMIT = int(Config.DAILY_MSG_LIMIT)      # Máx. mensajes entrantes por día


def _get_db():
    """Obtiene la instancia de Firestore (reutiliza la de firebase_service)."""
    from services.firebase_service import _get_db as fb_get_db
    return fb_get_db()


def _get_today_key() -> str:
    """Retorna la clave del día actual: '2026-03-04'."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _get_month_key() -> str:
    """Retorna la clave del mes actual: '2026-03'."""
    return datetime.now(timezone.utc).strftime("%Y-%m")


def _get_usage_doc():
    """Obtiene o crea el documento de uso del día actual."""
    db = _get_db()
    if not db:
        return None, None

    today = _get_today_key()
    doc_ref = db.collection("uso_diario").document(today)
    return doc_ref, today


def check_message_limit() -> bool:
    """
    Verifica si se pueden procesar más mensajes hoy.
    Retorna True si está dentro del límite, False si se excedió.
    """
    try:
        doc_ref, today = _get_usage_doc()
        if not doc_ref:
            return True  # Si Firestore falla, permitir (fail-open para no bloquear)

        doc = doc_ref.get()
        if doc.exists:
            data = doc.to_dict()
            msg_count = data.get("mensajes", 0)
            if msg_count >= DAILY_MSG_LIMIT:
                logger.warning(f"[Límite] Mensajes diarios agotados: {msg_count}/{DAILY_MSG_LIMIT}")
                return False
        return True
    except Exception as e:
        logger.error(f"[Límite] Error verificando mensajes: {e}")
        return True  # Fail-open


def check_ai_limit() -> bool:
    """
    Verifica si se pueden hacer más llamadas a la IA hoy y este mes.
    Retorna True si está dentro del límite, False si se excedió.
    """
    try:
        db = _get_db()
        if not db:
            return True

        today = _get_today_key()
        month = _get_month_key()

        # Verificar límite diario
        day_doc = db.collection("uso_diario").document(today).get()
        if day_doc.exists:
            ai_today = day_doc.to_dict().get("llamadas_ia", 0)
            if ai_today >= DAILY_AI_LIMIT:
                logger.warning(f"[Límite] IA diaria agotada: {ai_today}/{DAILY_AI_LIMIT}")
                return False

        # Verificar límite mensual
        month_doc = db.collection("uso_mensual").document(month).get()
        if month_doc.exists:
            ai_month = month_doc.to_dict().get("llamadas_ia", 0)
            if ai_month >= MONTHLY_AI_LIMIT:
                logger.warning(f"[Límite] IA mensual agotada: {ai_month}/{MONTHLY_AI_LIMIT}")
                return False

        return True
    except Exception as e:
        logger.error(f"[Límite] Error verificando IA: {e}")
        return True  # Fail-open


def increment_message_count() -> None:
    """Incrementa el contador de mensajes del día."""
    try:
        from firebase_admin import firestore as fs

        doc_ref, today = _get_usage_doc()
        if not doc_ref:
            return

        doc_ref.set({
            "fecha": today,
            "mensajes": fs.Increment(1),
            "ultima_actualizacion": datetime.now(timezone.utc),
        }, merge=True)

    except Exception as e:
        logger.error(f"[Límite] Error incrementando mensajes: {e}")


def increment_ai_count() -> None:
    """Incrementa el contador de llamadas a IA (diario y mensual)."""
    try:
        from firebase_admin import firestore as fs

        db = _get_db()
        if not db:
            return

        today = _get_today_key()
        month = _get_month_key()
        now = datetime.now(timezone.utc)

        # Incrementar diario
        db.collection("uso_diario").document(today).set({
            "fecha": today,
            "llamadas_ia": fs.Increment(1),
            "ultima_actualizacion": now,
        }, merge=True)

        # Incrementar mensual
        db.collection("uso_mensual").document(month).set({
            "mes": month,
            "llamadas_ia": fs.Increment(1),
            "ultima_actualizacion": now,
        }, merge=True)

        logger.info(f"[Límite] Llamada IA registrada para {today}")

    except Exception as e:
        logger.error(f"[Límite] Error incrementando IA: {e}")


def get_usage_stats() -> dict:
    """Retorna estadísticas de uso actuales (para monitoreo)."""
    try:
        db = _get_db()
        if not db:
            return {}

        today = _get_today_key()
        month = _get_month_key()

        stats = {
            "dia": today,
            "mes": month,
            "mensajes_hoy": 0,
            "ia_hoy": 0,
            "ia_mes": 0,
            "limite_mensajes_dia": DAILY_MSG_LIMIT,
            "limite_ia_dia": DAILY_AI_LIMIT,
            "limite_ia_mes": MONTHLY_AI_LIMIT,
        }

        day_doc = db.collection("uso_diario").document(today).get()
        if day_doc.exists:
            data = day_doc.to_dict()
            stats["mensajes_hoy"] = data.get("mensajes", 0)
            stats["ia_hoy"] = data.get("llamadas_ia", 0)

        month_doc = db.collection("uso_mensual").document(month).get()
        if month_doc.exists:
            stats["ia_mes"] = month_doc.to_dict().get("llamadas_ia", 0)

        return stats
    except Exception as e:
        logger.error(f"[Límite] Error obteniendo stats: {e}")
        return {}
