EMAIL_MEAL_PLAN_PROMPT = """
Create a 3-day Nigerian meal plan designed for healthy weight gain.

User details:
- Goal: {goal}
- Lifestyle: {lifestyle}
- Current diet: {diet}

STRICT RULES:
- Create exactly 3 days only: Day A, Day B, Day C
- Each day must include:
  - Breakfast
  - Lunch
  - Dinner
  - Optional snack
- Use Nigerian foods only
- Stay within a daily budget of NGN 5000
- Avoid repeating meals across days
- Vary protein and carbohydrate sources
- Do NOT include calorie counts
- Do NOT include medical claims

ROTATION INSTRUCTION (MANDATORY):
After Day C, clearly state that the user should rotate these three days continuously for the coming weeks.

CLOSING REQUIREMENT (MANDATORY):
End with ONE short motivational sentence encouraging consistency.
Do not ask any questions.
"""
