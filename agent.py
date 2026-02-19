from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from livekit.plugins import noise_cancellation
from livekit.plugins import google
from prompts import AGENT_INSTRUCTIONS, SESSION_INSTRUCTIONS
from tools import (
    get_weather, search_web, send_email, open_application, open_website,
    control_media, close_application,close_all, close_last, close_music, memorize, recall, memorize_event,
    recall_events_for_today, add_task_tool, list_tasks_tool, complete_task_tool,
    daily_summary, log_emotion, personal_statistics, teach_fact, ask_fact,
    recommend_capabilities, tell_joke, explain_topic, solve_exercise,
    generate_exercises, study_plan, intelligent_notepad, new_vscode_terminal, 
    search_website, shutdown_computer, restart_computer_secure, cancel_shutdown,
    open_folder, sleep_assistant, wake_assistant, bom_dia, vou_dormir, search_and_show,
    create_project_tool, project_status_tool, add_project_note_tool, add_project_step_tool,
    list_projects_tool, read_file_tool, create_file_tool, write_file_tool, analyze_code_tool,
    git_commit_tool, git_log_tool, git_status_tool, system_diagnosis_tool, system_status_tool, 
    heavy_processes_tool, create_cpu_watcher_tool, list_watchers_tool, stop_watcher_tool, plan_project,
    generate_exercise
)
from state_manager import load_state
from memory import load_memory, save_memory
from scheduler import start_scheduler
from context import get_user_context

# InicializaÃ§Ãµes
start_scheduler()
load_memory()
load_state()
load_dotenv()
get_user_context()
save_memory()

class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=AGENT_INSTRUCTIONS,
            llm=google.beta.realtime.RealtimeModel(
                voice="Leda",
                temperature=0.8,
            ),
            tools=[
                get_weather, search_web, send_email, open_application, open_website,
                control_media, close_application, 
                close_all, close_last, close_music, memorize, recall, memorize_event,
                recall_events_for_today, add_task_tool, list_tasks_tool, complete_task_tool,
                daily_summary, personal_statistics, log_emotion, teach_fact, ask_fact,
                recommend_capabilities, tell_joke, explain_topic, solve_exercise,
                generate_exercises, study_plan, intelligent_notepad, new_vscode_terminal, 
                search_website,shutdown_computer, restart_computer_secure, cancel_shutdown,
                open_folder, sleep_assistant, wake_assistant, bom_dia, vou_dormir, search_and_show,
                create_project_tool, project_status_tool, add_project_note_tool, add_project_step_tool,
                list_projects_tool, read_file_tool, create_file_tool, write_file_tool, analyze_code_tool,
                git_status_tool, git_commit_tool, git_log_tool, system_status_tool, system_diagnosis_tool,
                heavy_processes_tool, create_cpu_watcher_tool, list_watchers_tool, stop_watcher_tool,
                plan_project, generate_exercise
            ],
        )


async def entrypoint(ctx: agents.JobContext):
    session = AgentSession()

    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_input_options=RoomInputOptions(
            video_enabled=True,
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await ctx.connect()

    await session.generate_reply(
        instructions=SESSION_INSTRUCTIONS,
    )


if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
