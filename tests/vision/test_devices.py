from vision.devices import CameraDevice, find_camera_index, find_matching_device, list_camera_devices


def test_find_matching_device_case_insensitive_substring():
    devices = [
        CameraDevice(index=0, name="Realtek Webcam"),
        CameraDevice(index=1, name="Logitech HD Pro"),
    ]

    found = find_matching_device(devices, "logitech")

    assert found is not None
    assert found.index == 1


def test_find_matching_device_returns_none_when_nothing_matches():
    devices = [CameraDevice(index=0, name="Realtek Webcam")]

    assert find_matching_device(devices, "logitech") is None


def test_find_camera_index_uses_injected_device_list():
    devices = [CameraDevice(index=0, name="Alpha"), CameraDevice(index=1, name="Beta Cam")]

    assert find_camera_index("beta", devices=devices) == 1
    assert find_camera_index("nope", devices=devices) is None


def test_list_camera_devices_returns_real_devices():
    devices = list_camera_devices()

    assert isinstance(devices, list)
    for device in devices:
        assert isinstance(device, CameraDevice)
        assert device.name
