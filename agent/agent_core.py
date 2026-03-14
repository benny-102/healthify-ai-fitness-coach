from utils.email_sender import send_email
from agent.email_prompt import EMAIL_MEAL_PLAN_PROMPT

from storage.database import (
    get_user,
    upsert_user,
    reset_user,
    save_message
)
from agent.system_prompt import SYSTEM_PROMPT

import re


# -----------------------------
# STOP logic (ONLY after plan delivery)
# -----------------------------
STOP_WORDS = {
    "ok", "okay", "thanks", "thank you",
    "alright", "cool", "got it",
    "okay thanks", "thanks a lot"
}


def is_stop_message(text: str) -> bool:
    text = text.lower().strip()
    return text in STOP_WORDS and len(text.split()) <= 3


# -----------------------------
# Detect meal / diet intent
# -----------------------------
def is_meal_plan_request(text: str) -> bool:
    keywords = [
        "meal", "diet", "food", "eat",
        "meal plan", "nutrition",
        "weight gain plan", "weight loss plan"
    ]
    text = text.lower()
    return any(k in text for k in keywords)


# -----------------------------
# Email validation
# -----------------------------
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(text: str) -> bool:
    return EMAIL_REGEX.match(text.strip()) is not None


# -----------------------------
# Main handler
# -----------------------------
def handle_user_message(user_message: str, phone: str, llm_client):
    raw_message = user_message.strip()
    msg = raw_message.lower()

    # ---------- Reset ----------
    if msg == "/reset":
        reset_user(phone)
        return "✅ Your session has been reset. How can I help you today?"

    user = get_user(phone)

    if not user:
        upsert_user(phone)
        user = get_user(phone)

    # unpack user row (DB order)
    _, stage, has_greeted, goal, lifestyle, diet, email, _ = user

    # ---------- One-time Greeting ----------
    if not has_greeted:
        upsert_user(phone, has_greeted=1, stage="GOAL")
        return (
            "Hello! I’m Healthify — your WhatsApp fitness & nutrition assistant 🇳🇬\n\n"
            "I help with weight loss, fitness, and healthier eating — in a way that fits Nigerian daily life.\n\n"
            "What would you like help with today?"
        )

    # ---------- PLAN COMPLETE (STOP LOGIC ONLY HERE) ----------
    if stage == "PLAN_COMPLETE":
        if is_stop_message(msg):
            return ""

        upsert_user(phone, stage="GOAL")
        return "Sure — what would you like help with next?"

    # ---------- GOAL ----------
    if stage == "GOAL":
        upsert_user(phone, goal=raw_message)

        # Exercise-only path
        if not is_meal_plan_request(raw_message):
            upsert_user(phone, stage="EXERCISE")
            return "Got it 👍 Are you mostly active during the day, or more sedentary?"

        # Meal-related path
        upsert_user(phone, stage="LIFESTYLE")
        return "Got it 👍 Are you mostly active during the day, or more sedentary?"

    # ---------- EXERCISE ----------
    if stage == "EXERCISE":
        exercise_prompt = f"""
User goal: {goal}
Lifestyle: {raw_message}

Give a simple, beginner-friendly home workout plan for weight loss.

Rules:
- No equipment
- Nigerian context
- 4–6 bullet points
- Clear and practical
- End with one encouraging sentence
"""

        response = llm_client.generate(
            system_instruction=SYSTEM_PROMPT,
            user_prompt=exercise_prompt
        )

        upsert_user(phone, stage="PLAN_COMPLETE")
        return response.strip()

    # ---------- LIFESTYLE ----------
    if stage == "LIFESTYLE":
        upsert_user(phone, lifestyle=raw_message, stage="DIET")
        return (
            "Thanks. What does your typical diet look like?\n"
            "For example: rice, swallow, eggs, Indomie, snacks."
        )

    # ---------- DIET → ASK FOR EMAIL ----------
    if stage == "DIET":
        upsert_user(phone, diet=raw_message, stage="AWAITING_EMAIL")
        return (
            "This looks like a detailed meal plan.\n\n"
            "I can send a full, well-structured plan to your email "
            "(so it’s not cut short here).\n\n"
            "What email address should I use?"
        )

    # ---------- AWAITING EMAIL ----------
    if stage == "AWAITING_EMAIL":
        if not is_valid_email(raw_message):
            return "That doesn’t look like a valid email. Please send a correct email address."

        upsert_user(phone, email=raw_message, stage="PLAN_EMAIL_PENDING")
        return (
            "Got it 👍\n\n"
            "I’m preparing your personalised meal plan and will send it to your email shortly."
        )

    # ---------- SEND EMAIL ----------
    if stage == "PLAN_EMAIL_PENDING":
        email_prompt = EMAIL_MEAL_PLAN_PROMPT.format(
            goal=goal,
            lifestyle=lifestyle,
            diet=diet
        )

        plan_text = llm_client.generate(
            system_instruction=SYSTEM_PROMPT,
            user_prompt=email_prompt
        )

        send_email(
            to_email=email,
            subject="Your Personalised Healthify Meal Plan",
            body=plan_text
        )

        upsert_user(phone, stage="PLAN_COMPLETE")

        return (
            "✅ Your full meal plan has been sent to your email.\n\n"
            "You can come back anytime if you want changes or a new plan."
        )

    # ---------- Fallback ----------
    return ""
