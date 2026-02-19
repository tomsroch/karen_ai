# patterns.py
from datetime import datetime, timedelta
from memory import memory, get_tasks

def detect_weekly_patterns(days=7):
    now = datetime.now()
    start_date = now - timedelta(days=days)

    emotions = [
        e for e in memory.get("emotions", [])
        if datetime.fromisoformat(e["timestamp"]) >= start_date
    ]

    tasks = get_tasks(show_done=True)

    insights = []

    # --- PADRÃO EMOCIONAL ---
    if emotions:
        count = {"positivo": 0, "negativo": 0, "neutro": 0}
        night_negatives = 0

        for e in emotions:
            count[e["sentiment"]] += 1
            hour = datetime.fromisoformat(e["timestamp"]).hour
            if hour >= 21 and e["sentiment"] == "negativo":
                night_negatives += 1

        dominant = max(count, key=count.get)

        if dominant == "negativo" and count["negativo"] >= 3:
            insights.append(
                "Tenho notado que o teu humor tem sido mais negativo nos últimos dias."
            )

        if night_negatives >= 2:
            insights.append(
                "Tens ficado mais negativo à noite. Talvez estejas a exigir demasiado nessa altura."
            )

    # --- PADRÃO DE TAREFAS ---
    if tasks:
        completed = len([t for t in tasks if "✅" in t])
        pending = len([t for t in tasks if "❌" in t])

        if pending > completed and pending >= 3:
            insights.append(
                "Tens deixado acumular mais tarefas do que aquelas que concluis."
            )

        if completed >= 3:
            insights.append(
                "Tens conseguido concluir tarefas de forma consistente. Bom sinal."
            )

    return insights
