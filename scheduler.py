# scheduler.py
import schedule
import time
from datetime import datetime, timedelta
from memory import get_memory
from playsound import playsound
import threading
from state_manager import get_state, set_state

ALARM_FILE = "alarm.mp3"  # som de alarme local

def check_events():
    """
    Checa se algum evento está chegando e toca alarme
    """
    now = datetime.now()
    for event in get_memory():
        if "event_datetime" in event and not event.get("notified", False):
            event_dt = datetime.fromisoformat(event["event_datetime"])
            # se estiver dentro de 1 minuto do horário
            if abs((event_dt - now).total_seconds()) < 60:
                print(f"[Karen] Evento agora: {event['user']}")
                try:
                    playsound(ALARM_FILE)
                except Exception as e:
                    print(f"[Karen] Não consegui tocar alarme: {e}")
                # marca como notificado para não tocar de novo
                event["notified"] = True

def start_scheduler():
    """
    Loop que checa eventos a cada minuto
    """
    schedule.every(30).seconds.do(check_events)

    schedule_sleep_reminders_for_today()

    def run_loop():
        while True:
            schedule.run_pending()
            time.sleep(1)

    t = threading.Thread(target=run_loop, daemon=True)
    t.start()


def sleep_reminder(minutes_before: int):
    if not get_state("assistant_listening", True):
        return

    if minutes_before == 60:
        print("[Karen] 🛌 Daqui a 1 hora já devias estar a preparar-te para dormir.")
    elif minutes_before == 30:
        print("[Karen] 🛌 Falta cerca de 30 minutos para a hora ideal de dormir.")
    elif minutes_before == 10:
        print("[Karen] 🛌 Falta cerca de 10 minutos para a hora ideal de dormir.")

def schedule_sleep_reminders_for_today():
    now = datetime.now()
    today_key = now.strftime("%Y-%m-%d")

    # evita repetir no mesmo dia
    if get_state("sleep_reminders_date") == today_key:
        return

    weekday = now.weekday()  # 0=Segunda, 6=Domingo

    if weekday <= 4:
        # dias úteis → dormir 22:30
        target_time = now.replace(hour=22, minute=30, second=0, microsecond=0)
    else:
        # fim de semana → 01:00 (dia seguinte)
        target_time = (now + timedelta(days=1)).replace(
            hour=1, minute=0, second=0, microsecond=0
        )

    reminders = [
        (target_time - timedelta(hours=1), 60),
        (target_time - timedelta(minutes=30), 30),
    ]

    for reminder_time, minutes in reminders:
        if reminder_time > now:
            schedule.every().day.at(reminder_time.strftime("%H:%M")).do(
                sleep_reminder, minutes
            )

    set_state("sleep_reminders_date", today_key)


from interventions import decide_intervention, mark_intervention
from intervention_messages import emotional_check, task_nudge
from context import get_user_context

def scheduler_tick():
    action = decide_intervention()

    if not action:
        return

    context = get_user_context()

    if action == "emotional_check":
        message = emotional_check()

    elif action == "task_nudge":
        message = task_nudge(context["pending_tasks"])

    else:
        return

    # 👉 AQUI é onde a Karen fala
    # ex: enviar para o Agent / sessão
    print("[Karen intervenção]:", message)

    mark_intervention()


from patterns import detect_weekly_patterns
from pattern_speaker import speak_pattern

def daily_pattern_check():
    insights = detect_weekly_patterns()

    if not insights:
        return

    # ⚠️ escolhe só UM insight
    message = speak_pattern(insights[0])

    print("[Karen padrão]:", message)


from copilot import should_activate_copilot
from copilot_questions import get_copilot_question

def copilot_check():
    if not should_activate_copilot():
        return

    question = get_copilot_question()
    print("[Karen copiloto]:", question)


import psutil
from memory import list_watchers

def check_watchers():
    for w in list_watchers():
        if not w["active"]:
            continue

        if w["condition"]["type"] == "cpu":
            cpu = psutil.cpu_percent(interval=1)
            if cpu > w["condition"]["threshold"]:
                print(f"[Karen] ⚠️ CPU alto: {cpu}%")
