# app.py

import os
from dotenv import load_dotenv

# Load environment variables FIRST
load_dotenv()

# Temporary debug (safe to remove after confirming)
# print("EMAIL_ADDRESS:", os.getenv("EMAIL_ADDRESS"))
# print("EMAIL_PASSWORD SET:", bool(os.getenv("EMAIL_PASSWORD")))

from fastapi import FastAPI, Request
from twilio.rest import Client

from llm_client import GroqLLaMAClient
from agent.agent_core import handle_user_message
from storage.database import init_db

# --------------------------------------------------
# App setup
# --------------------------------------------------

app = FastAPI()


@app.on_event("startup")
def startup_event():
    # Initialize SQLite DB (users + messages tables)
    init_db()


# --------------------------------------------------
# Twilio setup
# --------------------------------------------------

TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_WHATSAPP_NUMBER = os.getenv("TWILIO_WHATSAPP_NUMBER")

twilio_client = Client(
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN
)

# --------------------------------------------------
# LLM client
# --------------------------------------------------

llm_client = GroqLLaMAClient()

# --------------------------------------------------
# Helpers
# --------------------------------------------------

MAX_WHATSAPP_LENGTH = 1500


def safe_whatsapp_text(text: str) -> str:
    if not text:
        return "👍 Got it."

    text = text.strip()

    if len(text) > MAX_WHATSAPP_LENGTH:
        return text[:MAX_WHATSAPP_LENGTH].rsplit(" ", 1)[0] + "…"

    return text


# --------------------------------------------------
# TWILIO WEBHOOK
# --------------------------------------------------

@app.post("/twilio/webhook")
async def twilio_webhook(request: Request):
    try:
        form = await request.form()

        user_message = form.get("Body")
        phone = form.get("From")

        if not user_message or not phone:
            return "OK"

        response_text = handle_user_message(
            user_message=user_message.strip(),
            phone=phone,
            llm_client=llm_client
        )

        response_text = safe_whatsapp_text(response_text)

        twilio_client.messages.create(
            from_=TWILIO_WHATSAPP_NUMBER,
            to=phone,
            body=response_text
        )

        return "OK"

    except Exception as e:
        print("Webhook error:", e)
        return "OK"
