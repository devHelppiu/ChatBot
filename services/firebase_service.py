"""
Firebase Service - Gestión de datos de usuarios en Cloud Firestore.
Almacena información de las interacciones del chatbot.
"""

import logging
from datetime import datetime, timezone

import firebase_admin
from firebase_admin import credentials, firestore

from config import Config

logger = logging.getLogger(__name__)

# ─── Inicialización de Firebase ───────────────────────────
_db = None


def _get_db():
    """Inicializa Firebase si no lo está y retorna la instancia de Firestore."""
    global _db
    if _db is not None:
        return _db

    try:
        # Si ya hay una app inicializada (Cloud Functions), usarla
        if firebase_admin._apps:
            _db = firestore.client()
            logger.info("Firebase conectado (app existente) ✅")
            return _db

        # Inicialización local con archivo de credenciales
        cred_path = Config.FIREBASE_CREDENTIALS_PATH
        if cred_path:
            cred = credentials.Certificate(cred_path)
            firebase_admin.initialize_app(cred)
        else:
            # En Cloud Functions se inicializa sin credenciales explícitas
            firebase_admin.initialize_app()

        _db = firestore.client()
        logger.info("Firebase inicializado correctamente ✅")
        return _db
    except Exception as e:
        logger.error(f"Error inicializando Firebase: {e}")
        return None


# ─── Operaciones de Usuario ──────────────────────────────


def save_user(phone: str, name: str) -> None:
    """
    Crea o actualiza el registro del usuario cuando da su nombre.
    """
    db = _get_db()
    if not db:
        return

    try:
        doc_ref = db.collection("usuarios").document(phone)
        doc = doc_ref.get()

        now = datetime.now(timezone.utc)

        if doc.exists:
            # Usuario existente: actualizar nombre y última interacción
            doc_ref.update({
                "nombre": name,
                "ultima_interaccion": now,
                "total_sesiones": firestore.Increment(1),
            })
            logger.info(f"[Firebase] Usuario actualizado: {phone}")
        else:
            # Nuevo usuario
            doc_ref.set({
                "telefono": phone,
                "nombre": name,
                "fecha_registro": now,
                "ultima_interaccion": now,
                "autorizacion_datos": False,
                "total_sesiones": 1,
                "sesiones": [],
            })
            logger.info(f"[Firebase] Nuevo usuario creado: {phone}")

    except Exception as e:
        logger.error(f"[Firebase] Error guardando usuario {phone}: {e}")


def save_data_consent(phone: str, authorized: bool) -> None:
    """
    Registra si el usuario autorizó el tratamiento de datos.
    """
    db = _get_db()
    if not db:
        return

    try:
        doc_ref = db.collection("usuarios").document(phone)
        doc_ref.update({
            "autorizacion_datos": authorized,
            "fecha_autorizacion": datetime.now(timezone.utc),
        })
        logger.info(f"[Firebase] Consentimiento guardado para {phone}: {authorized}")
    except Exception as e:
        logger.error(f"[Firebase] Error guardando consentimiento {phone}: {e}")


def save_session_result(phone: str, answers: dict, recommendation: str) -> None:
    """
    Guarda los resultados de una sesión completa (respuestas + recomendación).
    """
    db = _get_db()
    if not db:
        return

    try:
        now = datetime.now(timezone.utc)

        session_data = {
            "fecha": now,
            "respuestas": answers,
            "recomendacion": recommendation,
        }

        doc_ref = db.collection("usuarios").document(phone)
        doc_ref.update({
            "ultima_interaccion": now,
            "sesiones": firestore.ArrayUnion([session_data]),
        })
        logger.info(f"[Firebase] Sesión guardada para {phone}")

    except Exception as e:
        logger.error(f"[Firebase] Error guardando sesión {phone}: {e}")
