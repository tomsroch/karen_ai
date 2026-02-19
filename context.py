# context.py
from datetime import datetime
from memory import memory
from state_manager import get_state
from memory import get_tasks

def get_time_of_day():
    hour = datetime.now().hour
    if 6 <= hour < 12:
        return "morning"
    elif 12 <= hour < 18:
        return "afternoon"
    elif 18 <= hour < 23:
        return "evening"
    else:
        return "night"


def get_emotional_trend(last_n=5):
    emotions = memory.get("emotions", [])
    if not emotions:
        return "unknown"

    recent = emotions[-last_n:]
    score = {"positivo": 0, "negativo": 0, "neutro": 0}

    for e in recent:
        score[e["sentiment"]] += 1

    return max(score, key=score.get)


def has_tasks_today():
    tasks = get_tasks(show_done=False)
    return len(tasks) > 0


def get_user_context():
    context = {
        "time_of_day": get_time_of_day(),
        "emotional_trend": get_emotional_trend(),
        "has_tasks_today": has_tasks_today(),
        "pending_tasks": len(get_tasks(show_done=False)),
        "assistant_listening": get_state("assistant_listening", True)
    }

    context["should_interrupt"] = should_interrupt(context)
    return context


def should_interrupt(context):
    # regra 1: não interrompe se estiver "a dormir"
    if not context["assistant_listening"]:
        return False

    # regra 2: emoções negativas → possível intervenção
    if context["emotional_trend"] == "negativo":
        return True

    # regra 3: tarefas + fim do dia
    if context["has_tasks_today"] and context["time_of_day"] in ["evening", "night"]:
        return True

    return False
