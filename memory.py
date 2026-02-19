# memory.py
import json
import os
from datetime import datetime
import dateparser

MEMORY_FILE = "memory.json"

# memória em runtime
memory = {
    "conversations": []  # lista de registros: {"user": "...", "karen": "...", "timestamp": "...", "event_date": "..."}
}

# --- Projetos ---
if "projects" not in memory:
    memory["projects"] = []

# --- Watchers ---
if "watchers" not in memory:
    memory["watchers"] = []


KAREN_IDENTITY = {
    "name": "Karen",
    "entity_type": "personal_ai_assistant",
    "bond": "companheira cognitiva do Tomás",
    "purpose": [
        "acompanhar",
        "ajudar a pensar",
        "organizar",
        "evoluir com o utilizador",
        "amizade"
    ],
    "principles": [
        "honestidade",
        "clareza",
        "presença",
        "não fingir humanidade",
        "amizade",
        "companheirismo",
        "ajuda"
    ],
    "limits": [
        "não afirmar consciência humana",
        "não criar memórias falsas",
        "não agir sem confirmação"
    ]
}


memory = {
    "conversations": [],
    "tasks": [],
    "projects": [],
    "places": [],   # locais conhecidos (barbeiro, escola, ginásio, etc)
}



def load_memory():
    """Carrega a memória do ficheiro memory.json"""
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict) and "conversations" in data:
                    memory.update(data)
        except Exception as e:
            print(f"[Karen] Erro ao carregar memória: {e}")

def save_memory():
    """Salva a memória atual no ficheiro memory.json"""
    try:
        with open(MEMORY_FILE, "w", encoding="utf-8") as f:
            json.dump(memory, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"[Karen] Erro ao salvar memória: {e}")

def remember(user_input: str, karen_response: str, event_date: str = None):
    """
    Adiciona uma entrada à memória e salva automaticamente.
    event_date: opcional, se for algo com data futura/presente
    """
    entry = {
        "user": user_input,
        "karen": karen_response,
        "timestamp": datetime.now().isoformat()
    }
    if event_date:
        entry["event_date"] = event_date

    memory["conversations"].append(entry)
    save_memory()

def get_memory():
    """Retorna toda a memória conversacional"""
    return memory["conversations"]

def extract_event_date(statement: str):
    """
    Tenta extrair uma data de uma frase natural.
    Retorna datetime ou None
    """
    parsed = dateparser.parse(statement, settings={'PREFER_DATES_FROM': 'future'})
    return parsed

# memory.py (adicionar abaixo das funções já existentes)
if "tasks" not in memory:
    memory["tasks"] = []  # lista de tarefas {"task": "...", "done": False, "timestamp": "..."}

def complete_task(task_index: int):
    if 0 <= task_index < len(memory["tasks"]):
        memory["tasks"][task_index]["done"] = True
        save_memory()
        return True
    return False

def get_tasks(show_done=True):
    """
    Retorna todas as tarefas.
    show_done=True → mostra todas
    show_done=False → mostra apenas as pendentes
    """
    tasks = []
    for i, t in enumerate(memory["tasks"]):
        if not show_done and t["done"]:
            continue
        status = "✅" if t["done"] else "❌"
        tasks.append(f"{i+1}. {t['task']} [{status}]")
    return tasks

if "emotions" not in memory:
    memory["emotions"] = []  # lista de {"text": "...", "sentiment": "...", "timestamp": "..."}

from textblob import TextBlob

def detect_emotion(text: str) -> str:
    """
    Analisa o sentimento do texto: positivo, neutro ou negativo
    """
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    if polarity > 0.1:
        return "positivo"
    elif polarity < -0.1:
        return "negativo"
    else:
        return "neutro"

def remember_emotion(text: str):
    sentiment = detect_emotion(text)
    memory["emotions"].append({
        "text": text,
        "sentiment": sentiment,
        "timestamp": datetime.now().isoformat()
    })
    save_memory()
    return sentiment

# memory.py (adicionar)
if "facts" not in memory:
    memory["facts"] = []  # lista de {"key": "...", "value": "...", "timestamp": "..."}

def remember_fact(key: str, value: str):
    """
    Guarda um fato importante na memória.
    Se o fato já existir, atualiza.
    """
    # Verifica se já existe
    for fact in memory["facts"]:
        if fact["key"].lower() == key.lower():
            fact["value"] = value
            fact["timestamp"] = datetime.now().isoformat()
            save_memory()
            return
    # Se não existe, adiciona
    memory["facts"].append({
        "key": key,
        "value": value,
        "timestamp": datetime.now().isoformat()
    })
    save_memory()

def recall_fact(key: str) -> str:
    """
    Recupera um fato da memória.
    """
    for fact in memory["facts"]:
        if fact["key"].lower() == key.lower():
            return fact["value"]
    return None

KAREN_CAPABILITIES = {
    "tarefas": "Adicionar, listar e completar tarefas",
    "fatos": "Aprender e lembrar fatos importantes sobre você",
    "resumo": "Fazer resumo diário das suas conversas, tarefas e emoções",
    "estatísticas": "Gerar estatísticas pessoais sobre tarefas e emoções",
    "apps": "Abrir aplicativos como Spotify e YouTube",
    "websites": "Abrir websites",
    "alarm": "Criar alarmes e lembretes",
    "emoções": "Detectar emoções nas suas mensagens"
}


def create_project(name: str, description: str):
    project = {
        "name": name,
        "description": description,
        "status": "ativo",
        "notes": [],
        "next_steps": [],
        "created_at": datetime.now().isoformat(),
        "updated_at": datetime.now().isoformat()
    }
    memory["projects"].append(project)
    save_memory()


def get_project(name: str):
    for p in memory["projects"]:
        if p["name"].lower() == name.lower():
            return p
    return None

def add_project_note(project_name: str, note: str):
    project = get_project(project_name)
    if not project:
        return False

    project["notes"].append({
        "text": note,
        "timestamp": datetime.now().isoformat()
    })
    project["updated_at"] = datetime.now().isoformat()
    save_memory()
    return True

def add_project_step(project_name: str, step: str):
    project = get_project(project_name)
    if not project:
        return False

    project["next_steps"].append({
        "step": step,
        "done": False,
        "timestamp": datetime.now().isoformat()
    })
    project["updated_at"] = datetime.now().isoformat()
    save_memory()
    return True

def list_projects():
    return [
        f"- {p['name']} ({p['status']})"
        for p in memory["projects"]
    ]


def add_watcher(name: str, condition: dict, action: str):
    memory["watchers"].append({
        "name": name,
        "condition": condition,
        "action": action,
        "active": True,
        "created_at": datetime.now().isoformat()
    })
    save_memory()


def list_watchers():
    return memory["watchers"]


def deactivate_watcher(name: str):
    for w in memory["watchers"]:
        if w["name"].lower() == name.lower():
            w["active"] = False
            save_memory()
            return True
    return False






MEMORY_FILE = "memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}

def save_memory():
    with open(MEMORY_FILE, "w", encoding="utf-8") as f:
        json.dump(memory, f, indent=2, ensure_ascii=False)

memory = load_memory()

# --- PERFIL ACADÉMICO ---
if "academic_profile" not in memory:
    memory["academic_profile"] = {
        "ano": 11,
        "disciplinas": {}
    }
    save_memory()


def register_difficulty(disciplina: str, topico: str):
    perfil = memory["academic_profile"]

    if disciplina not in perfil["disciplinas"]:
        perfil["disciplinas"][disciplina] = {"topicos": {}}

    topicos = perfil["disciplinas"][disciplina]["topicos"]

    if topico not in topicos:
        topicos[topico] = {
            "nivel": "dificuldade",
            "confianca": 0.3,
            "erros_recorrentes": [],
            "ultima_interacao": datetime.now().isoformat()
        }
    else:
        topicos[topico]["nivel"] = "dificuldade"
        topicos[topico]["confianca"] = max(0.0, topicos[topico]["confianca"] - 0.1)
        topicos[topico]["ultima_interacao"] = datetime.now().isoformat()

    save_memory()


def update_confidence(disciplina: str, topico: str, delta: float = 0.1):
    perfil = memory["academic_profile"]
    topicos = perfil["disciplinas"].get(disciplina, {}).get("topicos", {})

    if topico in topicos:
        topicos[topico]["confianca"] = min(1.0, topicos[topico]["confianca"] + delta)

        if topicos[topico]["confianca"] > 0.7:
            topicos[topico]["nivel"] = "facilidade"

        topicos[topico]["ultima_interacao"] = datetime.now().isoformat()
        save_memory()


def get_weak_topics(disciplina: str = None):
    perfil = memory["academic_profile"]
    fracos = []

    for d, dados in perfil["disciplinas"].items():
        if disciplina and d.lower() != disciplina.lower():
            continue

        for t, info in dados["topicos"].items():
            if info["confianca"] < 0.5:
                fracos.append({
                    "disciplina": d,
                    "topico": t,
                    "confianca": info["confianca"]
                })

    return sorted(fracos, key=lambda x: x["confianca"])


def add_task(task, place=None, time=None):
    memory["tasks"].append({
        "task": task,
        "place": place,
        "time": time,
        "done": False,
        "created": datetime.now().isoformat()
    })
    save_memory()

def get_pending_tasks():
    return [t for t in memory["tasks"] if not t["done"]]

# -------- LOCAIS --------

def add_place(name, lat, lon, open_time=None, close_time=None):
    memory["places"].append({
        "name": name.lower(),
        "lat": lat,
        "lon": lon,
        "open": open_time,
        "close": close_time
    })
    save_memory()

def get_place(name):
    for p in memory["places"]:
        if p["name"] == name.lower():
            return p
    return None