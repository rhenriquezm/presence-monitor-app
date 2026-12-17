from app.sensor.detector import Detector


def make(**kwargs):
    detector = Detector(calibration_samples=5, **kwargs)
    clock = iter(x / 10 for x in range(100_000))

    def feed(distance, times=1):
        results = [detector.feed(distance, next(clock)) for _ in range(times)]
        return [r for r in results if r]

    feed(150, 5)
    return detector, feed


def test_calibrates_baseline():
    detector, _ = make()
    assert detector.baseline_cm == 150


def test_single_spike_is_ignored():
    _, feed = make()
    assert feed(40) == []
    assert feed(150, 5) == []


def test_sustained_change_is_one_event():
    detector, feed = make()
    events = feed(50, 20)
    assert len(events) == 1
    assert events[0].distance_cm == 50
    assert detector.occupied


def test_small_change_is_ignored():
    _, feed = make()
    assert feed(135, 20) == []


def test_cooldown_blocks_second_event():
    detector, feed = make(cooldown_s=60)
    assert len(feed(50, 5)) == 1
    feed(150, 5)
    assert not detector.occupied
    assert feed(50, 5) == []


def test_new_event_after_cooldown():
    _, feed = make(cooldown_s=1)
    assert len(feed(50, 5)) == 1
    feed(150, 20)
    assert len(feed(50, 5)) == 1


def test_permanent_change_becomes_baseline():
    detector, feed = make(rebaseline_s=2)
    assert len(feed(80, 50)) == 1
    assert detector.baseline_cm == 80
    assert not detector.occupied
