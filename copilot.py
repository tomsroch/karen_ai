# copilot.py
from context import get_user_context
from patterns import detect_weekly_patterns

def should_activate_copilot():
    context = get_user_context()

    # Só em certos momentos do dia
    if context["time_of_day"] not in ["afternoon", "evening", "night"]:
        return False

    # Se há tarefas ou padrões relevantes
    if context["has_tasks_today"]:
        return True

    patterns = detect_weekly_patterns()
    if patterns:
        return True

    return False
