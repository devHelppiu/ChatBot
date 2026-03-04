"""
Servicio de WhatsApp - Envío y recepción de mensajes via Meta Cloud API.
"""

import requests
import logging

from config import Config

logger = logging.getLogger(__name__)

WHATSAPP_API_URL = (
    f"https://graph.facebook.com/v21.0/{Config.WHATSAPP_PHONE_NUMBER_ID}/messages"
)


def send_message(to: str, text: str) -> dict:
    """Envía un mensaje de texto simple por WhatsApp."""
    headers = {
        "Authorization": f"Bearer {Config.WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"preview_url": False, "body": text},
    }
    try:
        response = requests.post(WHATSAPP_API_URL, headers=headers, json=payload)
        resp_json = response.json()
        logger.info(f"Mensaje enviado a {to} | Status: {response.status_code} | Response: {resp_json}")
        response.raise_for_status()
        return resp_json
    except requests.exceptions.RequestException as e:
        logger.error(f"Error enviando mensaje a {to}: {e} | Response: {getattr(e.response, 'text', 'N/A')}")
        return {"error": str(e)}


def send_interactive_buttons(to: str, body_text: str, buttons: list[dict]) -> dict:
    """
    Envía un mensaje interactivo con botones (máximo 3).
    buttons: [{"id": "btn_1", "title": "Opción 1"}, ...]
    """
    headers = {
        "Authorization": f"Bearer {Config.WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    button_rows = [
        {"type": "reply", "reply": {"id": b["id"], "title": b["title"][:20]}}
        for b in buttons[:3]
    ]
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": body_text},
            "action": {"buttons": button_rows},
        },
    }
    try:
        response = requests.post(WHATSAPP_API_URL, headers=headers, json=payload)
        resp_json = response.json()
        logger.info(f"Botones enviados a {to} | Status: {response.status_code} | Response: {resp_json}")
        response.raise_for_status()
        return resp_json
    except requests.exceptions.RequestException as e:
        logger.error(f"Error enviando botones a {to}: {e} | Response: {getattr(e.response, 'text', 'N/A')}")
        return {"error": str(e)}


def send_interactive_list(
    to: str, body_text: str, button_text: str, sections: list[dict]
) -> dict:
    """
    Envía un mensaje interactivo tipo lista.
    sections: [{"title": "Sección", "rows": [{"id": "row_1", "title": "Opción", "description": "..."}]}]
    """
    headers = {
        "Authorization": f"Bearer {Config.WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "list",
            "body": {"text": body_text},
            "action": {"button": button_text[:20], "sections": sections},
        },
    }
    try:
        response = requests.post(WHATSAPP_API_URL, headers=headers, json=payload)
        resp_json = response.json()
        logger.info(f"Lista enviada a {to} | Status: {response.status_code} | Response: {resp_json}")
        response.raise_for_status()
        return resp_json
    except requests.exceptions.RequestException as e:
        logger.error(f"Error enviando lista a {to}: {e} | Response: {getattr(e.response, 'text', 'N/A')}")
        return {"error": str(e)}


def extract_message_data(body: dict) -> dict | None:
    """
    Extrae los datos relevantes de un webhook entrante de WhatsApp.
    Retorna dict con 'from', 'type', 'text', 'button_id', 'list_id' o None.
    """
    try:
        entry = body.get("entry", [{}])[0]
        changes = entry.get("changes", [{}])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])

        if not messages:
            return None

        message = messages[0]
        sender = message["from"]
        msg_type = message.get("type", "")

        data = {"from": sender, "type": msg_type}

        if msg_type == "text":
            data["text"] = message["text"]["body"]
        elif msg_type == "interactive":
            interactive = message["interactive"]
            if interactive["type"] == "button_reply":
                data["button_id"] = interactive["button_reply"]["id"]
                data["text"] = interactive["button_reply"]["title"]
            elif interactive["type"] == "list_reply":
                data["list_id"] = interactive["list_reply"]["id"]
                data["text"] = interactive["list_reply"]["title"]
        else:
            data["text"] = ""

        return data
    except (KeyError, IndexError) as e:
        logger.error(f"Error extrayendo datos del mensaje: {e}")
        return None
