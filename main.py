"""
Cloud Function entry point para Firebase.
Expone la app Flask como una Cloud Function HTTP.
"""

from firebase_functions import https_fn
from firebase_functions.params import SecretParam

# Declarar los secrets que la función necesita
WHATSAPP_TOKEN = SecretParam("WHATSAPP_TOKEN")
WHATSAPP_PHONE_NUMBER_ID = SecretParam("WHATSAPP_PHONE_NUMBER_ID")
WEBHOOK_VERIFY_TOKEN = SecretParam("WEBHOOK_VERIFY_TOKEN")
OPENAI_API_KEY = SecretParam("OPENAI_API_KEY")
OPENAI_MODEL = SecretParam("OPENAI_MODEL")


@https_fn.on_request(
    region="us-central1",
    memory=256,
    timeout_sec=120,
    max_instances=2,
    min_instances=0,
    secrets=[
        WHATSAPP_TOKEN,
        WHATSAPP_PHONE_NUMBER_ID,
        WEBHOOK_VERIFY_TOKEN,
        OPENAI_API_KEY,
        OPENAI_MODEL,
    ],
)
def chatbot(req: https_fn.Request) -> https_fn.Response:
    """
    Cloud Function HTTP que sirve como webhook de WhatsApp.
    Envuelve la app Flask completa.
    """
    # Importar aquí para que los secrets ya estén disponibles como env vars
    from app import app

    with app.request_context(req.environ):
        rv = app.full_dispatch_request()
        return https_fn.Response(
            response=rv.get_data(),
            status=rv.status_code,
            headers=dict(rv.headers),
        )
