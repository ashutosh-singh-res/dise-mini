import math
import pytest

from dise.confidence import hoeffding_radius, hoeffding_interval


def test_hoeffding_radius():
    radius = hoeffding_radius(1000, 0.05)

    expected = math.sqrt(math.log(40) / 2000)

    assert radius == pytest.approx(expected)


def test_hoeffding_interval():
    lower, upper = hoeffding_interval(50, 100, 0.05)

    radius = math.sqrt(math.log(40) / 200)

    assert lower == pytest.approx(0.5 - radius)
    assert upper == pytest.approx(0.5 + radius)


def test_interval_is_bounded():
    lower, upper = hoeffding_interval(0, 100, 0.05)

    assert lower == 0
    assert upper <= 1


def test_invalid_sample_count():
    with pytest.raises(ValueError):
        hoeffding_radius(0, 0.05)


def test_invalid_delta():
    with pytest.raises(ValueError):
        hoeffding_radius(100, 1.0)


def test_invalid_success_count():
    with pytest.raises(ValueError):
        hoeffding_interval(101, 100, 0.05)