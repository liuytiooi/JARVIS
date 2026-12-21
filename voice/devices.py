from __future__ import annotations

from dataclasses import dataclass

import win32com.client


@dataclass(frozen=True)
class AudioDevice:
    name: str


def list_input_devices() -> list[AudioDevice]:
    """Real microphones SAPI can see (DOC-010). Enumeration works
    independently of whether actually capturing from one is currently
    allowed -- confirmed on this machine: this lists a real device even
    while the OS denies microphone access for recognition itself."""
    recognizer = win32com.client.Dispatch("SAPI.SpInprocRecognizer")
    tokens = recognizer.GetAudioInputs()
    return [AudioDevice(name=tokens.Item(i).GetDescription()) for i in range(tokens.Count)]


def list_output_devices() -> list[AudioDevice]:
    voice = win32com.client.Dispatch("SAPI.SpVoice")
    tokens = voice.GetAudioOutputs()
    return [AudioDevice(name=tokens.Item(i).GetDescription()) for i in range(tokens.Count)]


def find_matching_token(tokens, device_name: str):
    """Case-insensitive substring match against a SAPI token collection's
    descriptions (shared by both audio input and output selection).
    Returns None if nothing matches -- callers decide what that means."""
    needle = device_name.lower()
    for i in range(tokens.Count):
        token = tokens.Item(i)
        if needle in token.GetDescription().lower():
            return token
    return None
