import os
from pathlib import Path

# Cargar .env.development solo si existe (local dev). En Cloud Functions las vars se configuran como secrets.
env_path = Path(__file__).parent / ".env.development"
if env_path.exists():
    from dotenv import load_dotenv
    load_dotenv(env_path)


class Config:
    # Meta / WhatsApp
    WHATSAPP_TOKEN = (os.getenv("WHATSAPP_TOKEN") or "").strip()
    WHATSAPP_PHONE_NUMBER_ID = (os.getenv("WHATSAPP_PHONE_NUMBER_ID") or "").strip()
    WEBHOOK_VERIFY_TOKEN = (os.getenv("WEBHOOK_VERIFY_TOKEN") or "helppiu_verify").strip()

    # OpenAI
    OPENAI_API_KEY = (os.getenv("OPENAI_API_KEY") or "").strip()
    OPENAI_MODEL = (os.getenv("OPENAI_MODEL") or "gpt-4o-mini").strip()

    # API de carreras
    CAREERS_API_URL = os.getenv("CAREERS_API_URL", "")

    # Firebase
    FIREBASE_CREDENTIALS_PATH = os.getenv("FB_CREDENTIALS_PATH", "")

    # Límites de uso (protección de costos)
    DAILY_AI_LIMIT = os.getenv("DAILY_AI_LIMIT", "50")       # Recomendaciones IA por día
    MONTHLY_AI_LIMIT = os.getenv("MONTHLY_AI_LIMIT", "500")   # Recomendaciones IA por mes
    DAILY_MSG_LIMIT = os.getenv("DAILY_MSG_LIMIT", "1000")    # Mensajes totales por día

    # Flask
    FLASK_PORT = int(os.getenv("FLASK_PORT", 8000))
