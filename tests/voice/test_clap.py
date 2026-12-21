from voice.clap import DoubleClapDetector


def _clap_frame() -> list[float]:
    return [0.0] * 240 + [0.9] * 24 + [0.0] * 248


def test_detects_two_sharp_peaks_inside_the_interval():
    detector = DoubleClapDetector()

    assert not detector.process(_clap_frame(), 1.0)
    assert detector.process(_clap_frame(), 1.35)


def test_single_clap_does_not_wake():
    detector = DoubleClapDetector()

    assert not detector.process(_clap_frame(), 1.0)


def test_sustained_loud_sound_is_not_treated_as_a_clap():
    detector = DoubleClapDetector()
    sustained_sound = [0.75] * 512

    assert not detector.process(sustained_sound, 1.0)
    assert not detector.process(sustained_sound, 1.35)
