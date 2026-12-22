from __future__ import annotations

from datetime import datetime
from pathlib import Path
from queue import Empty, Queue
from threading import Thread

from ai_router import create_router
from ai_router.planner import AIRoutedPlanner
from automation import (
    AutomationProfiles,
    DistractionDetector,
    EventAutomation,
    EventRule,
    IdleAutomation,
    Reminder,
    ReminderScheduler,
    SmartSuggestionEngine,
)
from core import Core, Event, SystemState
from desktop import DesktopModule
from memory import MemoryModule
from plugins import PluginManager
from tools import ToolManager
from time_hacker import ActiveWindowMonitor, FocusSessionManager
from vision import CameraUnavailable, NullCameraProvider, VisionModule
from vision.providers import OpenCvCameraProvider
from voice import (
    ClapUnavailable,
    DoubleClapListener,
    STTTimeout,
    STTUnavailable,
    STTWorker,
    VoiceConversation,
    VoiceModule,
)
from voice.providers import WindowsSapiSTT, WindowsSapiTTS
from workflow import RuleBasedPlanner, WorkflowEngine


def _print_state_change(event: Event) -> None:
    print(f"[state] {event.payload['previous']} -> {event.payload['current']}")


def _read_cli_commands(commands: Queue[str | None]) -> None:
    """Wait for stdin without blocking the thread that owns Tk.

    Tk widgets must only be touched by their creating thread. Keeping input
    here lets the main thread pump desktop events while the terminal is idle.
    ``None`` is the end-of-input sentinel.
    """
    while True:
        try:
            line = input("> ")
        except EOFError:
            commands.put(None)
            return
        commands.put(line)


def main() -> None:
    core = Core()
    core.subscribe("StateChanged", _print_state_change)
    core.start()

    config = core.get_service("config")
    memory = MemoryModule(core, db_path=config.get("memory_db_path", "data/memory.db"))
    core.register_module("memory", memory)

    desktop = DesktopModule(core)
    core.register_module("desktop", desktop)

    # None = SAPI's own default device. Once a specific microphone/speaker
    # (e.g. a webcam's) should be used instead, set its name (or a distinct
    # substring of it -- see the "devices" CLI command) in config.json.
    input_device = config.get("voice_input_device")
    output_device = config.get("voice_output_device")

    stt_worker = STTWorker(lambda: WindowsSapiSTT(device_name=input_device))
    tts = WindowsSapiTTS(device_name=output_device)
    # The synchronous STT interface is retained for module consumers. The
    # interactive entry point below uses stt_worker so SAPI lives entirely on
    # its dedicated COM thread.
    voice = VoiceModule(core, stt=stt_worker, tts=tts)
    core.register_module("voice", voice)

    # Same pattern as Voice: None = default camera (index 0). Set
    # "camera_device" in config.json once a real webcam is connected --
    # see the "devices" CLI command for its exact name.
    camera_device = config.get("camera_device")
    try:
        camera = OpenCvCameraProvider(device_name=camera_device)
    except CameraUnavailable as exc:
        print(f"(camera unavailable: {exc})")
        camera = NullCameraProvider()
    vision = VisionModule(core, camera=camera)
    core.register_module("vision", vision)

    tools = ToolManager(core)
    core.register_module("tools", tools)

    plugins = PluginManager(core, tools)
    plugins.load_all(Path(__file__).parent / "plugins")
    core.register_module("plugins", plugins)

    ai_router = create_router(config)
    core.register_module("ai_router", ai_router)
    planner = AIRoutedPlanner(RuleBasedPlanner(tools), ai_router)
    workflow = WorkflowEngine(core, planner)
    core.register_module("workflow", workflow)

    reminder_events: Queue[Reminder] = Queue()
    reminder_scheduler = ReminderScheduler()
    event_rule_events: Queue[EventRule] = Queue()
    event_automation = EventAutomation(core, event_rule_events)
    idle_automation = IdleAutomation()
    automation_profiles = AutomationProfiles()
    smart_suggestions = SmartSuggestionEngine()
    focus_sessions = FocusSessionManager()
    active_window_monitor = ActiveWindowMonitor(desktop.get_active_window)
    distraction_keywords = config.get(
        "time_hacker_distraction_keywords",
        ["youtube shorts", "tiktok", "instagram reels"],
    )
    if isinstance(distraction_keywords, str):
        distraction_keywords = [distraction_keywords]
    distraction_detector = DistractionDetector(tuple(distraction_keywords))

    print(
        "JARVIS Core v0.1 -- type a message, 'remember key=value', 'recall key', "
        "'notify title|message', 'say text', 'ask public ...', 'ask private ...', 'ask council ...', "
        "'remind 10m|title|message', 'reminders', 'cancel reminder ID', "
        "'on event EventType|title|message', 'event automations', 'remove event ID', "
        "'when idle 5m|title|message', 'idle automations', 'remove idle ID', "
        "'profile save name|command;command', 'profile list', 'profile run name', 'profile delete name', "
        "'focus start 25m|goal', 'focus status', 'focus end', "
        "'focus app', "
        "'voice', 'wake', 'clap', 'camera', 'cursor', 'devices', or 'quit'."
    )
    commands: Queue[str | None] = Queue()
    voice_commands: Queue[str] = Queue()
    input_thread = Thread(target=_read_cli_commands, args=(commands,), daemon=True)
    input_thread.start()
    def on_voice_command(text: str) -> None:
        if text.casefold().strip() in {"stop", "stop speaking", "cancel", "quiet"}:
            voice.interrupt()
            return
        voice_commands.put(text)

    wake_words = config.get("voice_wake_words", ["jarvis", "자비스"])
    if isinstance(wake_words, str):
        wake_words = [wake_words]
    conversation = VoiceConversation(
        stt_worker,
        on_voice_command,
        wake_words=tuple(wake_words),
    )
    clap_events: Queue[None] = Queue()
    clap_listener: DoubleClapListener | None = None
    pending_voice = None
    try:
        while True:
            window_change = active_window_monitor.poll()
            if window_change is not None:
                core.publish(
                    Event(
                        type="ActiveWindowChanged",
                        source="time_hacker",
                        payload={
                            "previous_title": window_change.previous_title,
                            "title": window_change.current_title,
                        },
                    )
                )

            matched_keyword = distraction_detector.check(
                active_window_monitor.current_title,
                focus_active=focus_sessions.active is not None,
            )
            if matched_keyword is not None:
                core.publish(
                    Event(
                        type="PotentialDistractionDetected",
                        source="time_hacker",
                        payload={"keyword": matched_keyword},
                    )
                )
                desktop.notify(
                    "Possible distraction",
                    "You're in a focus session. Continue or end it with 'focus end'.",
                )

            ended_session = focus_sessions.poll()
            if ended_session is not None:
                desktop.notify("Focus session complete", ended_session.goal or "Your focus timer ended.")
                print("(focus session complete)")

            for idle_rule in idle_automation.poll():
                desktop.notify(idle_rule.title, idle_rule.message)
                print(f"(idle automation {idle_rule.id}) notified: {idle_rule.title}")

            try:
                due_reminder = reminder_events.get_nowait()
            except Empty:
                pass
            else:
                reminder_result = workflow.run(
                    f"notify {due_reminder.title}|{due_reminder.message}"
                )
                for item in reminder_result.results:
                    if item is not None:
                        print(f"(reminder {due_reminder.id}) {item}")

            try:
                due_rule = event_rule_events.get_nowait()
            except Empty:
                pass
            else:
                desktop.notify(due_rule.title, due_rule.message)
                print(f"(event automation {due_rule.id}) notified: {due_rule.title}")

            if pending_voice is not None:
                desktop.process_events()
                if not pending_voice.done():
                    continue
                try:
                    line = pending_voice.result()
                    print(f"(heard: {line!r})")
                except STTUnavailable as exc:
                    print(f"(voice input unavailable: {exc})")
                    pending_voice = None
                    continue
                except STTTimeout as exc:
                    print(f"({exc})")
                    pending_voice = None
                    continue
                pending_voice = None
                core.set_state(SystemState.LISTENING)
                core.publish(Event(type="UserRequested", source="voice", payload={"text": line}))
                idle_automation.record_activity()
            else:
                try:
                    clap_events.get_nowait()
                except Empty:
                    pass
                else:
                    if not conversation.running:
                        conversation.start()
                        print("(double clap detected: wake-word mode started)")
                    continue

                try:
                    line = voice_commands.get_nowait()
                    source = "voice"
                except Empty:
                    try:
                        line = commands.get(timeout=0.05)
                    except Empty:
                        desktop.process_events()
                        continue
                    source = "cli"

                desktop.process_events()
                if line is None:
                    break
                line = line.strip()

                if not line:
                    continue
                idle_automation.record_activity()
                if line.lower() in {"quit", "exit"}:
                    break

                if line.lower() == "reminders":
                    active = reminder_scheduler.list_reminders()
                    if not active:
                        print("(no active reminders)")
                    for reminder in active:
                        due_in = max(0, int((reminder.due_at - datetime.now()).total_seconds()))
                        print(f"{reminder.id}: {reminder.title} (in {due_in}s)")
                    continue

                if line.lower().startswith("cancel reminder "):
                    reminder_id = line[len("cancel reminder "):].strip()
                    print("(reminder cancelled)" if reminder_scheduler.cancel(reminder_id)
                          else "(reminder not found)")
                    continue

                if line.lower().startswith("remind "):
                    timing, separator, content = line[len("remind "):].partition("|")
                    title, second_separator, message = content.partition("|")
                    timing = timing.strip().lower()
                    multiplier = {"s": 1, "m": 60, "h": 3600}.get(timing[-1:])
                    try:
                        delay = int(timing[:-1]) * multiplier if multiplier else 0
                        if not separator or not second_separator or delay <= 0:
                            raise ValueError
                        reminder = reminder_scheduler.schedule_after(
                            delay, title, message, reminder_events.put
                        )
                    except ValueError:
                        print("(use: remind 10m|title|message; units are s, m, or h)")
                    except RuntimeError as exc:
                        print(f"(reminder unavailable: {exc})")
                    else:
                        print(f"(reminder {reminder.id} set for {timing})")
                    continue

                if line.lower() == "event automations":
                    rules = event_automation.list_rules()
                    if not rules:
                        print("(no event automations)")
                    for rule in rules:
                        print(f"{rule.id}: {rule.event_type} -> {rule.title}")
                    continue

                if line.lower().startswith("remove event "):
                    rule_id = line[len("remove event "):].strip()
                    print("(event automation removed)" if event_automation.remove(rule_id)
                          else "(event automation not found)")
                    continue

                if line.lower().startswith("on event "):
                    event_type, first_separator, content = line[len("on event "):].partition("|")
                    title, second_separator, message = content.partition("|")
                    try:
                        if not first_separator or not second_separator:
                            raise ValueError
                        rule = event_automation.add(event_type, title, message)
                    except ValueError:
                        print("(use: on event EventType|title|message)")
                    else:
                        print(f"(event automation {rule.id} added for {rule.event_type})")
                    continue

                if line.lower() == "idle automations":
                    rules = idle_automation.list_rules()
                    if not rules:
                        print("(no idle automations)")
                    for rule in rules:
                        print(f"{rule.id}: after {rule.delay_seconds:g}s -> {rule.title}")
                    continue

                if line.lower().startswith("remove idle "):
                    rule_id = line[len("remove idle "):].strip()
                    print("(idle automation removed)" if idle_automation.remove(rule_id)
                          else "(idle automation not found)")
                    continue

                if line.lower().startswith("when idle "):
                    timing, first_separator, content = line[len("when idle "):].partition("|")
                    title, second_separator, message = content.partition("|")
                    timing = timing.strip().lower()
                    multiplier = {"s": 1, "m": 60, "h": 3600}.get(timing[-1:])
                    try:
                        delay = int(timing[:-1]) * multiplier if multiplier else 0
                        if not first_separator or not second_separator:
                            raise ValueError
                        rule = idle_automation.add(delay, title, message)
                    except ValueError:
                        print("(use: when idle 5m|title|message; units are s, m, or h)")
                    else:
                        print(f"(idle automation {rule.id} added for {timing})")
                    continue

                if line.lower() == "profile list":
                    profiles = automation_profiles.list_profiles()
                    if not profiles:
                        print("(no workflow profiles)")
                    for profile in profiles:
                        print(f"{profile.name}: {len(profile.commands)} command(s)")
                    continue

                if line.lower() == "focus status":
                    active_focus = focus_sessions.active
                    if active_focus is None:
                        print("(no active focus session)")
                    else:
                        remaining = focus_sessions.seconds_remaining()
                        print(f"{active_focus.id}: {remaining}s remaining; {active_focus.goal or 'no goal set'}")
                    continue

                if line.lower() == "focus app":
                    active_window = desktop.get_active_window()
                    print(f"(active window: {active_window.title if active_window else 'unknown'})")
                    continue

                if line.lower() == "focus end":
                    ended_session = focus_sessions.finish()
                    if ended_session is None:
                        print("(no active focus session)")
                    else:
                        desktop.notify("Focus session ended", ended_session.goal or "Session ended early.")
                        print("(focus session ended)")
                    continue

                if line.lower().startswith("focus start "):
                    timing, separator, goal = line[len("focus start "):].partition("|")
                    timing = timing.strip().lower()
                    multiplier = {"s": 1, "m": 60, "h": 3600}.get(timing[-1:])
                    try:
                        duration = int(timing[:-1]) * multiplier if multiplier else 0
                        session = focus_sessions.start(duration, goal if separator else "")
                    except ValueError as exc:
                        print(f"(focus session unavailable: {exc})")
                    else:
                        desktop.notify("Focus session started", session.goal or f"{timing} focus timer")
                        print(f"(focus session {session.id} started for {timing})")
                    continue

                if line.lower().startswith("profile delete "):
                    profile_name = line[len("profile delete "):].strip()
                    print("(profile deleted)" if automation_profiles.delete(profile_name)
                          else "(profile not found)")
                    continue

                if line.lower().startswith("profile run "):
                    profile_name = line[len("profile run "):].strip()
                    try:
                        profile_results = automation_profiles.run(profile_name, workflow.run)
                    except KeyError:
                        print("(profile not found)")
                    else:
                        for result in profile_results:
                            for item in result.results:
                                if item is not None:
                                    print(item)
                            if result.error:
                                print(f"(profile stopped: {result.error})")
                                break
                    continue

                if line.lower().startswith("profile save "):
                    profile_name, separator, command_text = line[len("profile save "):].partition("|")
                    try:
                        if not separator:
                            raise ValueError
                        profile = automation_profiles.save(
                            profile_name, tuple(command_text.split(";"))
                        )
                    except ValueError as exc:
                        print(f"(invalid profile: {exc})")
                    else:
                        print(f"(profile {profile.name} saved with {len(profile.commands)} command(s))")
                    continue

                if line.lower() == "devices":
                    print("Input (microphone):")
                    for device in voice.list_input_devices():
                        print(f"  - {device.name}")
                    print("Output (speaker):")
                    for device in voice.list_output_devices():
                        print(f"  - {device.name}")
                    print("Camera:")
                    for device in vision.list_camera_devices():
                        print(f"  - {device.name}")
                    continue

                if line.lower() == "voice":
                    core.set_state(SystemState.LISTENING)
                    print("(listening...)")
                    pending_voice = stt_worker.listen_async()
                    continue

                if line.lower() == "wake":
                    if conversation.running:
                        conversation.stop(timeout=1.0)
                        print("(wake-word mode stopped)")
                    else:
                        conversation.start()
                        print("(wake-word mode started: say 'Jarvis' to begin)")
                    continue

                if line.lower() == "clap":
                    if clap_listener is not None and clap_listener.running:
                        clap_listener.stop()
                        clap_listener = None
                        print("(double-clap detection stopped)")
                    else:
                        try:
                            clap_listener = DoubleClapListener(lambda: clap_events.put(None))
                            clap_listener.start()
                        except ClapUnavailable as exc:
                            clap_listener = None
                            print(f"(double-clap detection unavailable: {exc})")
                        else:
                            print("(double-clap detection started; clap twice to wake)")
                    continue

                core.set_state(SystemState.LISTENING)
                core.publish(Event(type="UserRequested", source=source, payload={"text": line}))

            suggestion = smart_suggestions.observe(line)
            result = workflow.run(line)
            for item in result.results:
                if item is not None:
                    print(item)
            if result.error:
                print(f"(failed: {result.error})")
            if suggestion is not None:
                print(f"(suggestion: {suggestion})")
    finally:
        event_automation.close()
        reminder_scheduler.close()
        if clap_listener is not None:
            clap_listener.stop()
        conversation.stop(timeout=1.0)
        stt_worker.shutdown()
        tools.shutdown()
        vision.close()
        desktop.shutdown()
        memory.close()
        core.shutdown()


if __name__ == "__main__":
    main()
