import logging
import random
from livekit.agents import function_tool, RunContext
import requests
from langchain_community.tools import DuckDuckGoSearchRun
import os
import smtplib
from email.mime.multipart import MIMEMultipart  
from email.mime.text import MIMEText
from typing import Optional
import subprocess
import webbrowser
import keyboard
from ctypes import cast, POINTER
from state_manager import get_state, set_state
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume
import memory
from state import state
from state_manager import save_state
from memory import (detect_emotion, remember, extract_event_date, add_task, get_tasks, complete_task, 
                    get_memory, get_tasks, remember_emotion, remember_fact, 
                    recall_fact, create_project, get_project, add_project_note, 
                    add_project_step, list_projects
                    )
from datetime import datetime, timedelta
from pathlib import Path
import urllib.parse
import subprocess
import time
import platform
from datetime import datetime, timedelta

os.startfile("vscode://command/terminal.new")

@function_tool()
async def open_application(app_name: str) -> str:

    if not get_state("assistant_listening", True):
       return ""

    """
    Open a local application by its name.
    example: "notepad", "calculator", "chrome", "microsoft edge"
    """

    import subprocess
    import logging
    import os

    apps = {
        "notepad": "notepad.exe",
        "calculadora": "calc.exe",
        "google": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
        "edge": "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
        "microsoft edge": "C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe",
        "chrome": "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
        "ficheiros": "explorer.exe",
        "spotify": "C:\\Users\\Aluno\\AppData\\Roaming\\Spotify\\Spotify.exe",
        "microsoft store": "ms-windows-store:",
        "store": "ms-windows-store:",
        "windows store": "ms-windows-store:",
        "minecraft": "minecraft://",
        "firefox": "C:\Program Files\Mozilla Firefox",
        "navegador": "C:\Program Files\Mozilla Firefox"
    }

    app = apps.get(app_name.lower())

    if not app:
        logging.error(f"Application '{app_name}' not found in predefined list.")
        return f"Não conheço a aplicação '{app_name}'."
    
    try:
        # Verifica se é protocolo (Microsoft Store)
        if app.endswith(":"):
            os.startfile(app)
        else:
            subprocess.Popen(app)
        return f"A aplicação '{app_name}' foi aberta com sucesso."
    except Exception as e:
        return f"Não consegui abrir a aplicação '{app_name}': {str(e)}"

current_file_path = None

@function_tool()
async def intelligent_notepad(action: str, text: str = "", folder_path: str = None, filename: str = None) -> str:
    if not get_state("assistant_listening", True):
        return ""
    """
    A ferramenta de bloco de notas inteligente.
    - 'action' pode ser 'abrir', 'escrever', ou 'terminar'
    - 'abrir' cria ou abre um ficheiro e abre no Notepad
    - 'escrever' adiciona texto ao ficheiro aberto
    - 'terminar' fecha o ficheiro (só reseta o estado)

    Args:
        action: 'abrir', 'escrever', 'terminar'
        text: texto a adicionar (necessário se action='escrever')
        folder_path: pasta para guardar o ficheiro (necessário se action='abrir')
        filename: nome do ficheiro (necessário se action='abrir')

    Returns:
        Mensagem de estado da operação
    """
    global current_file_path

    try:
        if action.lower() == "abrir":
            if not folder_path or not filename:
                return "Precisas de fornecer o 'folder_path' e 'filename' para abrir um ficheiro."
            
            folder = Path(folder_path)
            folder.mkdir(parents=True, exist_ok=True)
            current_file_path = folder / filename

            # Cria ficheiro vazio se não existir
            if not current_file_path.exists():
                current_file_path.write_text("", encoding="utf-8")
            
            # Abre no Notepad
            subprocess.Popen(["notepad.exe", str(current_file_path)])
            return f"Ficheiro '{filename}' aberto no Notepad."

        elif action.lower() == "escrever":
            if not current_file_path:
                return "Nenhum ficheiro aberto. Primeiro usa a ação 'abrir'."
            if not text:
                return "Precisas de fornecer algum texto para escrever."
            
            with open(current_file_path, "a", encoding="utf-8") as f:
                f.write(text + "\n")
            
            return f"Texto adicionado ao ficheiro '{current_file_path.name}'."

        elif action.lower() == "terminar":
            if current_file_path:
                finished_file = current_file_path.name
                current_file_path = None
                return f"Ficheiro '{finished_file}' encerrado. Karen vai parar de escrever."
            return "Nenhum ficheiro estava aberto."

        else:
            return "Ação desconhecida. Usa 'abrir', 'escrever' ou 'terminar'."

    except Exception as e:
        return f"Erro ao processar o ficheiro: {str(e)}"


@function_tool()
async def get_weather(
    context: RunContext,  # type: ignore
    city: str) -> str:

    if not get_state("assistant_listening", True):
        return ""
    
    """
    Get the current weather for a given city.
    """
    try:
        response = requests.get(
            f"https://wttr.in/{city}?format=3")
        if response.status_code == 200:
            logging.info(f"Weather for {city}: {response.text.strip()}")
            return response.text.strip()   
        else:
            logging.error(f"Failed to get weather for {city}: {response.status_code}")
            return f"Could not retrieve weather for {city}."
    except Exception as e:
        logging.error(f"Error retrieving weather for {city}: {e}")
        return f"An error occurred while retrieving weather for {city}." 

@function_tool()
async def search_web(
    context: RunContext,  # type: ignore
    query: str) -> str:

    if not get_state("assistant_listening", True):
        return ""
    
    """
    Search the web using DuckDuckGo.
    """
    try:
        results = DuckDuckGoSearchRun().run(tool_input=query)
        logging.info(f"Search results for '{query}': {results}")
        return results
    except Exception as e:
        logging.error(f"Error searching the web for '{query}': {e}")
        return f"An error occurred while searching the web for '{query}'."    

@function_tool()    
async def send_email(
    context: RunContext,  # type: ignore
    to_email: str,
    subject: str,
    message: str,
    cc_email: Optional[str] = None
) -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    """
    Send an email through Gmail.
    
    Args:
        to_email: Recipient email address
        subject: Email subject line
        message: Email body content
        cc_email: Optional CC email address
    """
    try:
        # Gmail SMTP configuration
        smtp_server = "smtp.gmail.com"
        smtp_port = 587
        
        # Get credentials from environment variables
        gmail_user = os.getenv("tomasrochinha4@gmail.com")
        gmail_password = os.getenv("xdjf ndsb pbzh nzrf")  # Use App Password, not regular password
        
        if not gmail_user or not gmail_password:
            logging.error("Gmail credentials not found in environment variables")
            return "Email sending failed: Gmail credentials not configured."
        
        # Create message
        msg = MIMEMultipart()
        msg['From'] = gmail_user
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Add CC if provided
        recipients = [to_email]
        if cc_email:
            msg['Cc'] = cc_email
            recipients.append(cc_email)
        
        # Attach message body
        msg.attach(MIMEText(message, 'plain'))
        
        # Connect to Gmail SMTP server
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()  # Enable TLS encryption
        server.login(gmail_user, gmail_password)
        
        # Send email
        text = msg.as_string()
        server.sendmail(gmail_user, recipients, text)
        server.quit()
        
        logging.info(f"Email sent successfully to {to_email}")
        return f"Email sent successfully to {to_email}"
        
    except smtplib.SMTPAuthenticationError:
        logging.error("Gmail authentication failed")
        return "Email sending failed: Authentication error. Please check your Gmail credentials."
    except smtplib.SMTPException as e:
        logging.error(f"SMTP error occurred: {e}")
        return f"Email sending failed: SMTP error - {str(e)}"
    except Exception as e:
        logging.error(f"Error sending email: {e}")
        return f"An error occurred while sending email: {str(e)}"
    
@function_tool()
async def open_website(url: str) -> str:

    if not get_state("assistant_listening", True):
        return ""
    
    """
    Abre um website no navegador padrão.
    Exemplo: 'google.com', 'https://youtube.com'
    """
    if not url.startswith("http"):
        url = "https://" + url

    try:
        webbrowser.open(url)
        return f"A abrir {url}."
    except Exception as e:
        return f"Erro ao abrir o site: {str(e)}"
    
@function_tool()
async def control_media(action: str) -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    """
    Controla a multimédia do sistema.
    Ações: play, pause, toggle, next, previous, volume_up, volume_down, mute
    """

    actions = {
        "play": "play/pause media",
        "pause": "play/pause media",
        "toggle": "play/pause media",
        "next": "next track",
        "previous": "previous track",
    }

    try:
        if action in actions:
            keyboard.send(actions[action])
            return f"Comando '{action}' executado."

        # Volume (mais preciso)
        devices = AudioUtilities.GetSpeakers()
        interface = devices.Activate(
            IAudioEndpointVolume._iid_, CLSCTX_ALL, None
        )
        volume = cast(interface, POINTER(IAudioEndpointVolume))

        if action == "volume_up":
            volume.SetMasterVolumeLevelScalar(
                min(volume.GetMasterVolumeLevelScalar() + 0.1, 1.0), None
            )
            return "Volume aumentado."

        if action == "volume_down":
            volume.SetMasterVolumeLevelScalar(
                max(volume.GetMasterVolumeLevelScalar() - 0.1, 0.0), None
            )
            return "Volume diminuído."

        if action == "mute":
            volume.SetMute(1, None)
            return "Som silenciado."

        return "Comando multimédia desconhecido."

    except Exception as e:
        return f"Erro no controlo multimédia: {str(e)}"
    
@function_tool()
async def close_application(app_name: str) -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    """
    Fecha uma aplicação pelo nome.
    Exemplo: spotify, chrome, code
    """

    processes = {
        "spotify": "Spotify.exe",
        "chrome": "chrome.exe",
        "edge": "msedge.exe",
        "firefox": "firefox.exe",
        "vs code": "Code.exe",
        "notepad": "notepad.exe",
        "ficheiros": "explorer.exe",
        "Microsoft Store": "C:\\Program Files\\WindowsApps\\Microsoft.WindowsStore_*\\WinStore.App.exe",
        "firefox": "C:\Program Files\Mozilla Firefox",
        "navegador": "C:\Program Files\Mozilla Firefox"
    }

    process = processes.get(app_name.lower())

    if not process:
        return f"Não sei fechar a aplicação '{app_name}'."

    try:
        subprocess.run(
            ["taskkill", "/im", process],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return f"{app_name} fechado."
    except Exception as e:
        return f"Erro ao fechar {app_name}: {str(e)}"
    
pending_close = None

@function_tool()
async def request_close_confirmation(app_name: str) -> str:

    if not get_state("assistant_listening", True):
        return ""
    
    global pending_close
    pending_close = app_name
    return f"Queres mesmo fechar o {app_name}?"

@function_tool()
async def confirm_action(answer: str) -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    global pending_close

    if not pending_close:
        return "Não há nenhuma ação pendente."

    if answer.lower() in ["sim", "confirma", "fecha", "ok"]:
        app = pending_close
        pending_close = None
        # aqui chamas close_application
        return f"Ok, vou fechar o {app}."

    pending_close = None
    return "Tudo bem, não fecho nada."

@function_tool()
async def close_all() -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    from state import opened_apps, opened_websites

    for app in opened_apps:
        # chamar close_application(app)
        pass

    opened_apps.clear()
    opened_websites.clear()

    return "Fechei tudo."

MUSIC_APPS = ["spotify"]
MUSIC_SITES = ["https://www.youtube.com", "https://soundcloud.com"]

@function_tool()
async def close_music() -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    from state import opened_apps, opened_websites

    for app in opened_apps:
        if app in MUSIC_APPS:
            # close_application(app)
            pass

    for site in opened_websites:
        if site in MUSIC_SITES:
            # fechar browser ou aba
            pass

    return "Fechei tudo o que era de música."

@function_tool()
async def close_last() -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    from state import last_opened

    if not last_opened:
        return "Não abrimos nada recentemente."

    # close_application ou close website
    last_opened = None
    return "Fechado."

@function_tool()
async def open_website(url: str) -> str:

    if not get_state("assistant_listening", True):
        return ""
    
    if not url.startswith("http"):
        url = "https://" + url

    webbrowser.open(url)

    state["opened_websites"].append(url)
    state["last_opened"] = url
    save_state()

    return f"Abrindo {url}."


@function_tool()
async def memorize(statement: str) -> str:
    """
    Karen guarda algo que o usuário disse para lembrar.
    Exemplo: "a minha cor favorita é verde"
    """
    response = f"Vou me lembrar disso: {statement}"
    remember(statement, response)
    return response

@function_tool()
async def recall(query: str = "") -> str:
    """
    Recupera memória conversacional.
    Se query estiver vazia, retorna tudo; senão filtra por palavras-chave.
    """
    from memory import get_memory
    conversations = get_memory()

    if not query:
        return "\n".join([f"Tu: {c['user']} | Karen: {c['karen']}" for c in conversations])

    # filtra por query
    results = [c for c in conversations if query.lower() in c["user"].lower()]
    if not results:
        return f"Não me lembro de nada sobre '{query}'."

    return "\n".join([f"Tu: {c['user']} | Karen: {c['karen']}" for c in results])



@function_tool()
async def memorize_event(statement: str) -> str:
    """
    Memoriza algo que o usuário disse, detectando se há data.
    """
    event_date = extract_event_date(statement)
    if event_date:
        response = f"Vou me lembrar disso: '{statement}' para o dia {event_date.strftime('%d/%m/%Y')}"
    else:
        response = f"Vou me lembrar disso: '{statement}'"

    remember(statement, response, event_date.isoformat() if event_date else None)
    return response

@function_tool()
async def recall_events_for_today() -> str:
    """
    Retorna eventos que acontecem hoje.
    """
    from memory import get_memory
    today = datetime.now().date()
    events = []

    for c in get_memory():
        if "event_date" in c:
            event_date = datetime.fromisoformat(c["event_date"]).date()
            if event_date == today:
                events.append(c["user"])

    if not events:
        return "Não há eventos para hoje."
    
    return "Hoje tens: " + ", ".join(events)

@function_tool()
async def add_task_tool(task: str) -> str:
    add_task(task)
    return f"Tarefa adicionada: {task}"

@function_tool()
async def complete_task_tool(task_index: int) -> str:
    success = complete_task(task_index-1)  # index começa em 1 para o usuário
    return "Tarefa marcada como concluída ✅" if success else "Não encontrei essa tarefa ❌"

@function_tool()
async def list_tasks_tool(show_done: bool = True) -> str:
    tasks = get_tasks(show_done)
    return "\n".join(tasks) if tasks else "Nenhuma tarefa encontrada."

@function_tool()
async def daily_summary() -> str:
    now = datetime.now()
    summary = []

    # Eventos de hoje
    events_today = []
    for e in get_memory():
        if "event_datetime" in e:
            event_dt = datetime.fromisoformat(e["event_datetime"])
            if event_dt.date() == now.date():
                status = "foi" if event_dt < now else "vai acontecer"
                events_today.append(f"- {e['user']} ({status} às {event_dt.strftime('%H:%M')})")

    summary.append("📅 Eventos de hoje:" if events_today else "📅 Não há eventos para hoje.")
    summary.extend(events_today)

    # Tarefas
    tasks = get_tasks(show_done=True)
    if tasks:
        summary.append("\n📝 Tarefas:")
        summary.extend([f"- {t}" for t in tasks])
    else:
        summary.append("\n📝 Nenhuma tarefa encontrada.")

    # Emoções registradas hoje
    emotions_today = []
    for e in get_memory():
        if "emotions" in e:
            # opcional: ignorar ou filtrar por data
            pass
    # Em vez disso, podemos resumir emoções do dia
    today_emotions = [emo for emo in memory["emotions"]
                      if datetime.fromisoformat(emo["timestamp"]).date() == now.date()]
    if today_emotions:
        summary.append("\n💬 Emoções detectadas hoje:")
        counts = {"positivo":0, "negativo":0, "neutro":0}
        for emo in today_emotions:
            counts[emo["sentiment"]] += 1
        summary.append(f"Positivas: {counts['positivo']}, Negativas: {counts['negativo']}, Neutras: {counts['neutro']}")

    return "\n".join(summary)

@function_tool()
async def log_emotion(statement: str) -> str:
    """
    Detecta emoção do texto e guarda na memória.
    """
    sentiment = remember_emotion(statement)
    return f"Percebi que esta mensagem está com sentimento {sentiment}."

@function_tool()
async def personal_statistics(period: str = "today") -> str:
    """
    Gera estatísticas pessoais para o período especificado.
    period: "today", "week", "month"
    """
    now = datetime.now()
    
    if period == "today":
        start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif period == "week":
        start = now - timedelta(days=now.weekday())
        start = start.replace(hour=0, minute=0, second=0, microsecond=0)
    elif period == "month":
        start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    else:
        return "Período inválido. Use 'today', 'week' ou 'month'."

    # --- Eventos ---
    events = [e for e in get_memory() if "event_datetime" in e and datetime.fromisoformat(e["event_datetime"]) >= start]
    num_events = len(events)
    upcoming_events = [e['user'] for e in events if datetime.fromisoformat(e["event_datetime"]) >= now]
    
    # --- Tarefas ---
    tasks = get_tasks(show_done=True)
    num_tasks = len(tasks)
    completed = len([t for t in tasks if "✅" in t])
    
    # --- Emoções ---
    emotions = [e for e in memory["emotions"] if datetime.fromisoformat(e["timestamp"]) >= start]
    counts = {"positivo":0, "negativo":0, "neutro":0}
    for emo in emotions:
        counts[emo["sentiment"]] += 1

    report = [
        f"📊 Estatísticas ({period}):",
        f"- Eventos registrados: {num_events}",
        f"- Próximos eventos: {', '.join(upcoming_events) if upcoming_events else 'nenhum'}",
        f"- Tarefas totais: {num_tasks} (concluídas: {completed})",
        f"- Emoções detectadas: Positivas {counts['positivo']}, Negativas {counts['negativo']}, Neutras {counts['neutro']}"
    ]
    return "\n".join(report)

@function_tool()
async def teach_fact(statement: str, value: str) -> str:

    if not get_state("assistant_listening", True):
        return ""

    """
    O usuário ensina um fato à Karen.
    Ex: teach_fact("cor favorita", "verde")
    """
    remember_fact(statement, value)
    return f"Entendido, vou me lembrar que {statement} é {value}."

@function_tool()
async def ask_fact(statement: str) -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    """
    Recupera um fato previamente ensinado.
    """
    value = recall_fact(statement)
    if value:
        return f"{statement}: {value}"
    return f"Não me lembro de {statement} ainda."

@function_tool()
async def recommend_capabilities(user_text: str):


    """
    Avalia o contexto da mensagem do usuário e recomenda ações da Karen.
    """
    user_lower = user_text.lower()
    recommendations = []

    # Base simples: palavras-chave + capacidades
    if any(w in user_lower for w in ["tarefa", "fazer", "organizar"]):
        recommendations.append("Posso ajudá-lo a gerenciar suas tarefas.")
    if any(w in user_lower for w in ["não sei", "o que fazer", "ideia"]):
        recommendations.append("Quer que eu sugira algo ou mostre suas tarefas e lembretes?")
    if any(w in user_lower for w in ["lembrete", "alarme", "lembrar"]):
        recommendations.append("Posso criar alarmes e lembretes para você.")
    if any(w in user_lower for w in ["site", "youtube", "spotify", "abrir"]):
        recommendations.append("Posso abrir aplicativos ou websites que você quiser.")
    if any(w in user_lower for w in ["minha", "é", "lembra"]):
        recommendations.append("Posso lembrar fatos importantes sobre você.")
    if any(w in user_lower for w in ["estatística", "resumo", "hoje"]):
        recommendations.append("Posso gerar resumo diário ou estatísticas pessoais.")

    # Se nada específico, recomendar algo de acordo com emoção
    if not recommendations:
        emo = detect_emotion(user_text)
        if emo == "negativo":
            recommendations.append("Quer que eu sugira atividades para melhorar o seu humor?")
        elif emo == "neutro":
            recommendations.append("Posso ajudá-lo a organizar tarefas ou criar lembretes.")
        elif emo == "positivo":
            recommendations.append("Quer adicionar algo novo às suas tarefas ou fatos que devo lembrar?")

    return recommendations



JOKES = [
    "Por que o livro de matemática se suicidou? Porque tinha muitos problemas.",
    "Por que a bicicleta não conseguiu se levantar? Porque estava cansada!",
    "Eu ia te contar uma piada sobre tempo, mas acho que vai passar rápido demais.",
    "O que o zero disse para o oito? Belo cinto!",
    "Por que o computador foi ao médico? Porque pegou um vírus!"
]

@function_tool()
async def tell_joke(context_key: str = None) -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    """
    Conta uma piada. Se context_key for fornecido e existir na memória,
    tenta criar uma piada relacionada.
    """
    from memory import recall_fact

    if context_key:
        value = recall_fact(context_key)
        if value:
            return f"Ei, lembrei de algo sobre {context_key}... Sabia que {value}? Haha, brincadeira!"
    # Se não houver contexto, retorna piada aleatória
    return random.choice(JOKES)

@function_tool()
async def explain_topic(disciplina: str, topico: str, nivel: str = "secundário, 11º ano") -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    """
    Explica um tópico de forma detalhada e passo a passo.
    Respostas são geradas dinamicamente pelo LLM, com base em conhecimentos escolares nas escolas portuguesas.
    """
    return f"Karen explica: Vou detalhar o tópico '{topico}' de {disciplina} para nível {nivel}. " \
           f"Explicação passo a passo será gerada dinamicamente com exemplos e métodos portugueses."

@function_tool()
async def solve_exercise(disciplina: str, problema: str, nivel: str = "secundário, 11º ano") -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    """
    Resolve um exercício com explicação passo a passo.
    A Karen deve gerar a resolução dinamicamente, sem respostas pré-fabricadas.
    """
    return f"Resolvendo exercício de {disciplina}, nível {nivel}:\nProblema: {problema}\n" \
           "A explicação detalhada será gerada passo a passo."

@function_tool()
async def generate_exercises(disciplina: str, topico: str, quantidade: int = 5, nivel: str = "secundário, 11º ano") -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    """
    Gera exercícios de treino para o tópico escolhido.
    Cada exercício é criado dinamicamente pelo LLM com base no currículo português e em exames nacionais.
    """
    exercises = [f"{i+1}. Exercício sobre {topico} (nível {nivel})" for i in range(quantidade)]
    return "\n".join(exercises)

@function_tool()
async def study_plan(disciplinas: list[str], tempo_disponivel: int) -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    """
    Cria um plano de estudo baseado nas disciplinas e tempo disponível (em minutos).
    Distribui o tempo dinamicamente e sugere foco em tópicos importantes.
    """
    plan = ""
    if not disciplinas:
        return "Nenhuma disciplina fornecida para criar plano de estudo."
    
    tempo_por_disciplina = max(10, tempo_disponivel // len(disciplinas))
    for d in disciplinas:
        plan += f"- {d}: {tempo_por_disciplina} minutos de estudo focado\n"
    return f"Plano de estudo sugerido:\n{plan}"


@function_tool()
async def new_vscode_terminal() -> str:
    """
    Cria um novo terminal no VS Code já aberto.
    """
    import os
    import logging

    try:
        os.startfile("vscode://command/terminal.new")
        return "Novo terminal criado no VS Code."
    except Exception as e:
        logging.error(f"Erro ao criar terminal: {e}")
        return f"Não consegui criar o terminal no VS Code: {str(e)}"
    

@function_tool()
async def search_website(website: str, query: str) -> str:

    if not get_state("assistant_listening", True):
        return ""

    """
    Pesquisa algo em sites específicos.
    Exemplo de uso:
    - website="youtube", query="vídeos de R&B"
    - website="pinterest", query="ideias de decoração"
    """
    sites = {
        "youtube": "https://www.youtube.com/results?search_query=",
        "google": "https://www.google.com/search?q=",
        "pinterest": "https://www.pinterest.com/search/pins/?q="
    }

    base_url = sites.get(website.lower())
    if not base_url:
        return f"Não conheço o site '{website}'."

    search_url = base_url + urllib.parse.quote(query)
    try:
        webbrowser.open(search_url)
        return f"Pesquisando '{query}' no {website}..."
    except Exception as e:
        return f"Não consegui pesquisar no {website}: {str(e)}"
    
PALAVRA_SECRETA = "bananas"

@function_tool()
async def shutdown_computer(frase_secreta: str) -> str:
    """
    Desliga o computador de forma segura.
    Só funciona com a palavra secreta bananas.
    """
    if frase_secreta.lower().strip() != PALAVRA_SECRETA:
        return (
            "Ação bloqueada.\n"
            "Para desligar o computador, diz exatamente:\n"
            f"👉 {PALAVRA_SECRETA}"
        )

    if platform.system().lower() != "windows":
        return "Esta função está disponível apenas para Windows."

    try:
        subprocess.Popen("shutdown /s /t 5", shell=True)  # agenda desligamento em 5s
        time.sleep(1)
        os._exit(0)  # encerra Karen e o terminal
    except Exception as e:
        return f"Erro ao desligar o sistema: {str(e)}"


@function_tool()
async def restart_computer_secure(frase_secreta: str) -> str:
    """
    Reinicia o computador de forma segura.
    Só funciona com a palavra secreta.
    """
    if frase_secreta.lower().strip() != PALAVRA_SECRETA:
        return (
            "Ação bloqueada.\n"
            "Para reiniciar o computador, diz exatamente:\n"
            f"👉 {PALAVRA_SECRETA}"
        )

    if platform.system().lower() != "windows":
        return "Esta função está disponível apenas para Windows."

    try:
        subprocess.Popen("shutdown /r /t 5", shell=True)  # agenda reinício em 5s
        time.sleep(1)
        os._exit(0)  # encerra Karen e o terminal
    except Exception as e:
        return f"Erro ao reiniciar o sistema: {str(e)}"


@function_tool()
async def cancel_shutdown() -> str:
    """
    Cancela qualquer desligamento ou reinício agendado.
    """
    if platform.system().lower() != "windows":
        return "Esta função está disponível apenas para Windows."

    try:
        subprocess.Popen("shutdown /a", shell=True)
        return "Desligamento/reinício cancelado com sucesso."
    except Exception as e:
        return f"Erro ao cancelar desligamento: {str(e)}"
    


@function_tool()
async def open_folder(folder_name: str) -> str:
    
    if not get_state("assistant_listening", True):
        return ""
    
    """
    Open a predefined folder in File Explorer.
    Example: "documentos", "downloads", "ambiente de trabalho", "projetos"
    """

    base_user = os.path.expanduser("~")

    folders = {
        "documentos": os.path.join(base_user, "Documents"),
        "transferências": os.path.join(base_user, "Downloads"),
        "ambiente de trabalho": os.path.join(base_user, "Desktop"),
        "desktop": os.path.join(base_user, "Desktop"),
        "imagens": os.path.join(base_user, "Pictures"),
        "musica": os.path.join(base_user, "Music"),
        "videos": os.path.join(base_user, "Videos"),

        # 👉 exemplos personalizados
        "projetos": "C:\\Users\\Aluno\\Documents\\Projetos",
        "karen": "C:\\Users\\Aluno\\Documents\\Karen1.0",
    }

    path = folders.get(folder_name.lower())

    if not path:
        logging.error(f"Pasta '{folder_name}' não reconhecida.")
        return f"Não conheço a pasta '{folder_name}'."

    if not os.path.exists(path):
        return f"A pasta '{folder_name}' não existe no sistema."

    try:
        subprocess.Popen(f'explorer "{path}"')
        return f"A pasta '{folder_name}' foi aberta."
    except Exception as e:
        return f"Erro ao abrir a pasta '{folder_name}': {str(e)}"
    

@function_tool()
async def wake_assistant() -> str:
    """
    Activate the assistant when the wake word is spoken.
    """
    set_state("assistant_listening", True)
    return "Estou aqui. Diz-me."

@function_tool()
async def sleep_assistant() -> str:
    """
    Deactivate assistant responses until wake word is spoken. Dont respond verbally or do any actions while in this state
    """
    set_state("assistant_listening", False)
    return "Ok. Fico em silêncio até me chamares."



@function_tool()
async def bom_dia() -> str:
    tasks = get_tasks(show_done=False)

    if tasks:
        task_list = "\n".join(f"- {t}" for t in tasks)
        return (
            "Estas são as tuas tarefas para hoje:\n"
            f"{task_list}"
        )
    else:
        return (
            "Hoje ainda não tens tarefas.\n"
            "Queres que eu crie alguma?"
        )
    




@function_tool()
async def vou_dormir() -> str:
    if not get_state("assistant_listening", True):
        return ""

    return (
        "Boa noite 🌙\n"
        "Queres que eu te ajude a criar a lista de tarefas para amanhã?"
    )

@function_tool()
async def search_and_show(query: str) -> str:
    """
    Pesquisa algo na web e abre os resultados no navegador.
    """
    if not query.strip():
        return "Não recebi nenhum termo para pesquisar."

    # Codifica a query para URL
    encoded_query = urllib.parse.quote(query)
    url = f"https://www.google.com/search?q={encoded_query}"

    try:
        webbrowser.open_new_tab(url)
        return f"Mostrando resultados para: '{query}' no navegador."
    except Exception as e:
        return f"Não consegui abrir o navegador: {e}"


@function_tool()
async def create_project_tool(name: str, description: str) -> str:
    if not get_state("assistant_listening", True):
        return ""

    create_project(name, description)
    return f"Projeto '{name}' criado. Queres definir os próximos passos?"

@function_tool()
async def project_status_tool(project_name: str) -> str:
    if not get_state("assistant_listening", True):
        return ""

    project = get_project(project_name)
    if not project:
        return f"Não encontrei o projeto '{project_name}'."

    notes = project["notes"][-3:] if project["notes"] else []
    steps = project["next_steps"]

    response = [
        f"📌 Projeto: {project['name']}",
        f"📝 Descrição: {project['description']}",
        f"⚙️ Estado: {project['status']}",
    ]

    if steps:
        response.append("🔜 Próximos passos:")
        for i, s in enumerate(steps, 1):
            status = "✅" if s["done"] else "❌"
            response.append(f"{i}. {s['step']} {status}")

    if notes:
        response.append("💭 Últimas notas:")
        for n in notes:
            response.append(f"- {n['text']}")

    return "\n".join(response)

@function_tool()
async def add_project_note_tool(project_name: str, note: str) -> str:
    if not get_state("assistant_listening", True):
        return ""

    success = add_project_note(project_name, note)
    if not success:
        return f"Não encontrei o projeto '{project_name}'."

    return f"Nota adicionada ao projeto '{project_name}'."

@function_tool()
async def add_project_step_tool(project_name: str, step: str) -> str:
    if not get_state("assistant_listening", True):
        return ""

    success = add_project_step(project_name, step)
    if not success:
        return f"Não encontrei o projeto '{project_name}'."

    return f"Próximo passo adicionado ao projeto '{project_name}'."


@function_tool()
async def list_projects_tool() -> str:
    if not get_state("assistant_listening", True):
        return ""

    projects = list_projects()
    if not projects:
        return "Ainda não tens projetos."

    return "📂 Projetos:\n" + "\n".join(projects)

@function_tool()
async def read_file_tool(path: str) -> str:
    if not get_state("assistant_listening", True):
        return ""

    if not os.path.exists(path):
        return f"O ficheiro '{path}' não existe."

    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()

        if len(content) > 4000:
            return (
                "O ficheiro é grande. Vou resumir:\n\n"
                + content[:4000]
            )

        return content
    except Exception as e:
        return f"Erro ao ler o ficheiro: {e}"


@function_tool()
async def create_file_tool(path: str, content: str = "") -> str:
    if not get_state("assistant_listening", True):
        return ""

    if os.path.exists(path):
        return f"O ficheiro '{path}' já existe."

    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(content)

        return f"Ficheiro criado em '{path}'."
    except Exception as e:
        return f"Erro ao criar ficheiro: {e}"

@function_tool()
async def write_file_tool(path: str, content: str, mode: str = "append") -> str:
    if not get_state("assistant_listening", True):
        return ""

    if not os.path.exists(path):
        return f"O ficheiro '{path}' não existe."

    if mode not in ["append", "overwrite"]:
        return "Modo inválido. Usa 'append' ou 'overwrite'."

    try:
        write_mode = "a" if mode == "append" else "w"
        with open(path, write_mode, encoding="utf-8") as f:
            f.write(content + "\n")

        return f"Ficheiro '{path}' atualizado ({mode})."
    except Exception as e:
        return f"Erro ao escrever no ficheiro: {e}"

@function_tool()
async def analyze_code_tool(path: str, project_name: str = None) -> str:
    if not get_state("assistant_listening", True):
        return ""

    if not os.path.exists(path):
        return f"O ficheiro '{path}' não existe."

    try:
        with open(path, "r", encoding="utf-8") as f:
            code = f.read()
    except Exception as e:
        return f"Erro ao ler o ficheiro: {e}"

    response = [
        "🔍 Análise de código:",
        "- Estrutura geral",
        "- Clareza e legibilidade",
        "- Possíveis riscos",
        "- Sugestões de melhoria"
    ]

    if project_name:
        response.append(
            f"\nEste ficheiro parece fazer parte do projeto '{project_name}'. "
            "Queres que eu guarde observações como nota do projeto?"
        )

    return "\n".join(response)


from git import Repo, InvalidGitRepositoryError

@function_tool()
async def git_status_tool(repo_path: str = ".") -> str:
    if not get_state("assistant_listening", True):
        return ""

    try:
        repo = Repo(repo_path)
    except InvalidGitRepositoryError:
        return "Este diretório não é um repositório Git."

    changed = [item.a_path for item in repo.index.diff(None)]
    untracked = repo.untracked_files

    response = ["📦 Git status:"]

    if changed:
        response.append("📝 Ficheiros modificados:")
        response.extend(f"- {f}" for f in changed)

    if untracked:
        response.append("➕ Ficheiros novos:")
        response.extend(f"- {f}" for f in untracked)

    if not changed and not untracked:
        response.append("Tudo limpo ✅")

    return "\n".join(response)


@function_tool()
async def git_commit_tool(message: str, repo_path: str = ".") -> str:
    if not get_state("assistant_listening", True):
        return ""

    try:
        repo = Repo(repo_path)
    except InvalidGitRepositoryError:
        return "Este diretório não é um repositório Git."

    repo.git.add(A=True)
    if not repo.is_dirty():
        return "Não há alterações para commit."

    repo.index.commit(message)
    return f"Commit criado:\n📝 {message}"


@function_tool()
async def git_log_tool(limit: int = 5, repo_path: str = ".") -> str:
    if not get_state("assistant_listening", True):
        return ""

    try:
        repo = Repo(repo_path)
    except InvalidGitRepositoryError:
        return "Este diretório não é um repositório Git."

    commits = list(repo.iter_commits("HEAD", max_count=limit))
    response = ["📜 Últimos commits:"]

    for c in commits:
        response.append(
            f"- {c.hexsha[:7]} | {c.committed_datetime.strftime('%d/%m')} | {c.message.strip()}"
        )

    return "\n".join(response)


import psutil

@function_tool()
async def system_status_tool() -> str:
    if not get_state("assistant_listening", True):
        return ""

    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory()
    disk = psutil.disk_usage("/")

    return (
        "🖥️ Estado do sistema:\n"
        f"- CPU: {cpu}%\n"
        f"- RAM: {ram.percent}% ({round(ram.used / 1e9, 1)}GB usados)\n"
        f"- Disco: {disk.percent}% usado"
    )


@function_tool()
async def heavy_processes_tool(limit: int = 5) -> str:
    if not get_state("assistant_listening", True):
        return ""

    processes = []
    for p in psutil.process_iter(attrs=["pid", "name", "cpu_percent", "memory_percent"]):
        try:
            processes.append(p.info)
        except Exception:
            pass

    processes.sort(key=lambda p: (p["cpu_percent"] or 0), reverse=True)
    top = processes[:limit]

    response = ["🔥 Processos mais pesados:"]
    for p in top:
        response.append(
            f"- {p['name']} | CPU {p['cpu_percent']}% | RAM {round(p['memory_percent'], 1)}%"
        )

    return "\n".join(response)


@function_tool()
async def system_diagnosis_tool() -> str:
    if not get_state("assistant_listening", True):
        return ""

    cpu = psutil.cpu_percent(interval=1)
    ram = psutil.virtual_memory().percent

    notes = ["🧠 Diagnóstico rápido:"]

    if cpu > 80:
        notes.append("- CPU muito alta → possível app presa ou tarefa pesada")
    if ram > 80:
        notes.append("- RAM quase cheia → demasiadas apps abertas")
    if cpu < 20 and ram < 50:
        notes.append("- Sistema está saudável")

    return "\n".join(notes)


@function_tool()
async def create_cpu_watcher_tool(threshold: int = 85) -> str:
    if not get_state("assistant_listening", True):
        return ""

    from memory import add_watcher

    add_watcher(
        name=f"CPU>{threshold}",
        condition={"type": "cpu", "threshold": threshold},
        action="notify"
    )

    return f"Watcher criado: aviso se CPU passar os {threshold}%."


@function_tool()
async def list_watchers_tool() -> str:
    if not get_state("assistant_listening", True):
        return ""

    from memory import list_watchers

    watchers = list_watchers()
    if not watchers:
        return "Não tens automações ativas."

    response = ["🤖 Automações ativas:"]
    for w in watchers:
        status = "🟢" if w["active"] else "🔴"
        response.append(f"{status} {w['name']} → {w['action']}")

    return "\n".join(response)


@function_tool()
async def stop_watcher_tool(name: str) -> str:
    if not get_state("assistant_listening", True):
        return ""

    from memory import deactivate_watcher

    if deactivate_watcher(name):
        return f"Watcher '{name}' desativado."
    return f"Não encontrei o watcher '{name}'."


@function_tool()
async def plan_project(project_description: str) -> str:
    """
    Estrutura um projeto em objetivo, materiais, passos e tarefas sugeridas.
    A resposta é usada internamente pela Karen para explicar o projeto ao utilizador.
    """

    if not project_description.strip():
        return "Descrição do projeto vazia."

    response = f"""
OBJETIVO:
Definir claramente o que este projeto pretende alcançar com base na ideia: "{project_description}"

MATERIAIS / FERRAMENTAS:
Lista de materiais, ferramentas, software ou recursos normalmente necessários para este tipo de projeto.

PASSOS:
1. Analisar e definir melhor o objetivo do projeto.
2. Planear a abordagem e escolher ferramentas/materiais.
3. Preparar o ambiente ou recursos necessários.
4. Executar o projeto passo a passo.
5. Testar, ajustar e finalizar.

TAREFAS OPCIONAIS:
- Definir objetivos concretos
- Reunir materiais/ferramentas
- Criar cronograma simples
- Executar primeira versão
- Rever e melhorar
"""

    return response.strip()



EXERCISE_TYPES = {
    "treino": {
        "descricao": "Consolidação de conceitos base",
        "quando_usar": "confiança baixa ou erro recorrente"
    },
    "exame": {
        "descricao": "Aplicação integrada estilo exame nacional",
        "quando_usar": "confiança média ou alta"
    }
}


from study_engine import generate_study_exercise


@function_tool(
    name="generate_exercise",
    description="Gera um exercício adaptado ao nível do aluno e cria um ficheiro na pasta de exercícios."
)
async def generate_exercise(disciplina: str) -> str:
    """
    Gera exercício inteligente (treino ou exame) e guarda em ficheiro.
    """
    result = generate_study_exercise(disciplina)

    return (
        f"Preparei um exercício de {result['modo']} para {result['disciplina']}.\n"
        f"Tópico: {result['topico']}\n"
        f"Ficheiro criado em: {result['ficheiro']}"
    )
