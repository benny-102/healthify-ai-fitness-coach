# utils/intent.py

from typing import List


# --------------------------------------------------
# Nutrition Keywords
# --------------------------------------------------

NUTRITION_KEYWORDS: List[str] = [
    # General nutrition
    "food", "eat", "eating", "diet", "meal", "meals", "nutrition",
    "calories", "protein", "carbs", "fat", "fats",

    # Meal timing
    "breakfast", "lunch", "dinner", "snack", "snacks",

    # Goals (food context)
    "what should i eat",
    "foods for",
    "healthy meals",
    "meal plan",

    # Nigerian food context
    "rice", "beans", "yam", "plantain", "garri", "swallow",
    "soup", "egusi", "ogbono", "okra",
    "fish", "chicken", "meat", "eggs",

    # Preparation
    "boiled", "fried", "grilled", "roasted"
]


# --------------------------------------------------
# Public Function
# --------------------------------------------------

def is_nutrition_intent(user_message: str) -> bool:
    """
    Determines whether the user's message is nutrition-related.

    Args:
        user_message: Raw user input

    Returns:
        True if nutrition-related, else False
    """

    if not user_message:
        return False

    message = user_message.lower()

    # Strong phrase-based triggers (high confidence)
    if _contains_strong_nutrition_phrases(message):
        return True

    # Keyword-based fallback
    for keyword in NUTRITION_KEYWORDS:
        if keyword in message:
            return True

    return False


# --------------------------------------------------
# Internal Helpers
# --------------------------------------------------

def _contains_strong_nutrition_phrases(message: str) -> bool:
    """
    High-confidence phrases that almost always imply nutrition intent.
    """

    strong_phrases = [
        "what should i eat",
        "what can i eat",
        "what to eat",
        "foods for weight",
        "diet for",
        "meal for",
        "meal plan",
        "eating to"
    ]

    return any(phrase in message for phrase in strong_phrases)