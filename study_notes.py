import os
from datetime import datetime

BASE_PATH = os.path.expanduser("~/Documentos/exercícios")

DISCIPLINE_FOLDERS = {
    "Matemática A": "Matemática",
    "Física e Química A": "FQ",
    "Biologia e Geologia": "BioGeo"
}

def create_exercise_note(
    disciplina: str,
    topico: str,
    enunciado: str,
    origem: str = "Karen",
    objetivo: str = ""
):
    folder = DISCIPLINE_FOLDERS.get(disciplina)

    if not folder:
        raise ValueError("Disciplina sem pasta definida")

    path = os.path.join(BASE_PATH, folder)
    os.makedirs(path, exist_ok=True)

    filename = f"{topico}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"
    file_path = os.path.join(path, filename)

    content = f"""Disciplina: {disciplina}
Ano: 11.º
Tópico: {topico}
Origem: {origem}
Objetivo: {objetivo}

Enunciado:
{enunciado}

---
Notas da Karen:
"""

    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)

    return file_path
