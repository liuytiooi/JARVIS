from voice.devices import AudioDevice, find_matching_token, list_input_devices, list_output_devices


class _FakeToken:
    def __init__(self, description: str) -> None:
        self._description = description

    def GetDescription(self) -> str:
        return self._description


class _FakeTokenCollection:
    def __init__(self, descriptions: list[str]) -> None:
        self._tokens = [_FakeToken(d) for d in descriptions]

    @property
    def Count(self) -> int:
        return len(self._tokens)

    def Item(self, index: int) -> _FakeToken:
        return self._tokens[index]


def test_find_matching_token_matches_case_insensitive_substring():
    tokens = _FakeTokenCollection(["Realtek High Definition Audio", "Logitech Webcam Mic"])

    found = find_matching_token(tokens, "webcam")

    assert found is not None
    assert found.GetDescription() == "Logitech Webcam Mic"


def test_find_matching_token_returns_none_when_nothing_matches():
    tokens = _FakeTokenCollection(["Realtek High Definition Audio"])

    assert find_matching_token(tokens, "webcam") is None


def test_list_output_devices_returns_real_devices():
    devices = list_output_devices()

    assert isinstance(devices, list)
    assert len(devices) >= 1  # a real desktop always has at least one output
    for device in devices:
        assert isinstance(device, AudioDevice)
        assert device.name


def test_list_input_devices_returns_a_list():
    devices = list_input_devices()

    assert isinstance(devices, list)
    for device in devices:
        assert isinstance(device, AudioDevice)
        assert device.name
