# intervention_messages.py

def emotional_check():
    return (
        "Notei que hoje não estás no teu melhor.\n"
        "Queres aliviar a cabeça por 2 minutos ou preferes silêncio?"
    )

def task_nudge(pending):
    return (
        f"Ainda tens {pending} tarefa(s) pendente(s) hoje.\n"
        "Queres fechar uma rápida agora ou deixar para amanhã?"
    )
