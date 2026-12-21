from __future__ import annotations

from dataclasses import dataclass

from pygrabber.dshow_graph import FilterGraph


@dataclass(frozen=True)
class CameraDevice:
    index: int
    name: str


def list_camera_devices() -> list[CameraDevice]:
    """Real camera names via DirectShow (OpenCV alone only gives numeric
    indices, no names). Confirmed working on this machine -- finds a
    device even though it turned out to be a phantom entry, not real
    hardware (this machine has no built-in camera)."""
    names = FilterGraph().get_input_devices()
    return [CameraDevice(index=i, name=name) for i, name in enumerate(names)]


def find_matching_device(devices: list[CameraDevice], device_name: str) -> CameraDevice | None:
    """Case-insensitive substring match, mirroring voice/devices.py's
    find_matching_token. Pure function -- takes the device list rather than
    enumerating itself, so it's testable without real hardware."""
    needle = device_name.lower()
    for device in devices:
        if needle in device.name.lower():
            return device
    return None


def find_camera_index(device_name: str, devices: list[CameraDevice] | None = None) -> int | None:
    devices = devices if devices is not None else list_camera_devices()
    match = find_matching_device(devices, device_name)
    return match.index if match else None