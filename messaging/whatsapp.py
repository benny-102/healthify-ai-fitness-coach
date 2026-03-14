# messaging/whatsapp.py

import os
import requests

WHATSAPP_TOKEN = os.getenv("WHATSAPP_ACCESS_TOKEN")
PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID")

GRAPH_API_URL = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"


def extract_message(payload: dict):
    """
    Extract phone number and text from WhatsApp webhook payload.
    """
    try:
        entry = payload["entry"][0]
        change = entry["changes"][0]
        value = change["value"]
        messages = value.get("messages")

        if not messages:
            return None, None

        message = messages[0]
        phone_number = message["from"]
        text = message["text"]["body"]

        return phone_number, text

    except (KeyError, IndexError):
        return None, None


def send_whatsapp_message(to: str, text: str):
    print("TOKEN:", WHATSAPP_TOKEN[:10])
    print("PHONE ID:", PHONE_NUMBER_ID)

    """
    Send a simple text message via WhatsApp Cloud API.
    """
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {
            "body": text
        }
    }

    response = requests.post(GRAPH_API_URL, json=payload, headers=headers)

    # 🔍 VERY IMPORTANT: log response if it fails
    if response.status_code != 200:
        print("WhatsApp API ERROR:", response.status_code)
        print(response.text)

    response.raise_for_status()