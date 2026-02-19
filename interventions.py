# interventions.py
from datetime import datetime
from context import get_user_context

# memória simples em runtime (anti-spam)
last_intervention = {
    "date": None
}

def can_intervene_today():
    today = datetime.now().date()
    return last_intervention["date"] != today


def mark_intervention():
    last_intervention["date"] = datetime.now().date()


def decide_intervention():
    context = get_user_context()

    if not can_intervene_today():
        return None

    if not context["should_interrupt"]:
        return None

    # Decide o tipo de intervenção
    if context["emotional_trend"] == "negativo":
        return "emotional_check"

    if context["has_tasks_today"]:
        return "task_nudge"

    return None
