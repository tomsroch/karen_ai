# study_engine.py
from memory import get_weak_topics
from study_notes import create_exercise_note

def generate_study_exercise(disciplina: str):
    fracos = get_weak_topics(disciplina)

    if fracos:
        topico = fracos[0]["topico"]
        modo = "treino"
    else:
        topico = "geral"
        modo = "exame"

    enunciado = f"Exercício ({modo}) sobre {topico}."

    path = create_exercise_note(
        disciplina=disciplina,
        topico=topico,
        enunciado=enunciado,
        origem="Karen",
        objetivo=f"Modo {modo}"
    )

    return {
        "disciplina": disciplina,
        "topico": topico,
        "modo": modo,
        "ficheiro": path
    }
