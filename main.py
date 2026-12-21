from __future__ import annotations

from pathlib import Path
from queue import Empty, Queue
from threading import Thread

from ai_router import create_router
from ai_router.planner import AIRoutedPlanner
from core import Core, Event, SystemState
from desktop import DesktopModule
from memory import MemoryModule
from plugins import PluginManager
from tools import ToolManager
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

    print(
        "JARVIS Core v0.1 -- type a message, 'remember key=value', 'recall key', "
        "'notify title|message', 'say text', 'ask public ...', 'ask private ...', 'ask council ...', "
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
                if line.lower() in {"quit", "exit"}:
                    break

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

            result = workflow.run(line)
            for item in result.results:
                if item is not None:
                    print(item)
            if result.error:
                print(f"(failed: {result.error})")
    finally:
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
