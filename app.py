"""
Chatbot de Orientación Vocacional - Helppiu
Aplicación Flask con webhook de WhatsApp (Meta Cloud API).
"""

import logging
from flask import Flask, request, jsonify

from config import Config
from services.whatsapp_service import extract_message_data
from chatbot_handler import handle_message

# ─── Logging ──────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# ─── Flask App ────────────────────────────────────────────
app = Flask(__name__)


# ─── Webhook Verification (GET) ──────────────────────────
@app.route("/webhook", methods=["GET"])
def verify_webhook():
    """
    Meta envía un GET para verificar el webhook.
    Debe responder con el hub.challenge si el token coincide.
    """
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")

    if mode == "subscribe" and token == Config.WEBHOOK_VERIFY_TOKEN:
        logger.info("Webhook verificado exitosamente ✅")
        return challenge, 200
    else:
        logger.warning(f"Verificación de webhook fallida. Token recibido: {token}")
        return "Forbidden", 403


# ─── Webhook Messages (POST) ──────────────────────────────
@app.route("/webhook", methods=["POST"])
def receive_message():
    """
    Recibe mensajes entrantes de WhatsApp y los procesa.
    Siempre responde 200 para que Meta no reintente.
    """
    body = request.get_json()

    if not body:
        return jsonify({"status": "no body"}), 400

    # Verificar que es un evento de WhatsApp
    if body.get("object") != "whatsapp_business_account":
        return jsonify({"status": "not whatsapp"}), 200

    message_data = extract_message_data(body)

    if message_data:
        logger.info(f"Mensaje recibido de {message_data['from']}: {message_data.get('text', '')}")
        try:
            handle_message(message_data)
        except Exception as e:
            logger.error(f"Error procesando mensaje: {e}", exc_info=True)

    return jsonify({"status": "ok"}), 200


# ─── Health Check ─────────────────────────────────────────
@app.route("/", methods=["GET"])
def health_check():
    """Endpoint de health check."""
    return jsonify({
        "status": "running",
        "service": "Helppiu Chatbot",
        "version": "1.0.0",
    }), 200


# ─── Estadísticas de uso ─────────────────────────────────
@app.route("/stats", methods=["GET"])
def usage_stats():
    """Endpoint para ver el consumo actual vs los límites."""
    from services.usage_limiter import get_usage_stats
    stats = get_usage_stats()
    return jsonify(stats), 200


# ─── Run ──────────────────────────────────────────────────
if __name__ == "__main__":
    logger.info(f"🚀 Helppiu Chatbot iniciando en puerto {Config.FLASK_PORT}...")
    app.run(
        host="0.0.0.0",
        port=Config.FLASK_PORT,
        debug=False,
    )
