# state_manager.py

import json
import os
from state import state

STATE_FILE = "state.json"


def load_state():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            state.update(data)


def save_state():
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)


# ✅ ADICIONAR ESTAS FUNÇÕES

def get_state(key, default=None):
    return state.get(key, default)


def set_state(key, value, persist=True):
    state[key] = value
    if persist:
        save_state()
