# copilot_questions.py
from context import get_user_context

def get_copilot_question():
    context = get_user_context()

    # Emoções negativas
    if context["emotional_trend"] == "negativo":
        return (
            "Preferes agora:\n"
            "1️⃣ aliviar a cabeça\n"
            "2️⃣ resolver algo pequeno\n"
            "3️⃣ descansar sem culpa"
        )

    # Tarefas pendentes
    if context["has_tasks_today"]:
        return (
            "O que faz mais sentido agora?\n"
            "1️⃣ fechar uma tarefa\n"
            "2️⃣ planear amanhã\n"
            "3️⃣ parar por hoje"
        )

    # Default estratégico
    return (
        "Queres que o resto do dia seja:\n"
        "1️⃣ produtivo\n"
        "2️⃣ leve\n"
        "3️⃣ misto"
    )
