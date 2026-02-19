# pattern_speaker.py
import random

def speak_pattern(insight):
    openers = [
        "Notei um padrão teu:",
        "Algo que reparei nos últimos dias:",
        "Isto pode ser útil saberes:"
    ]
    return f"{random.choice(openers)}\n{insight}"
