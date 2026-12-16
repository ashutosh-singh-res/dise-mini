
from dise.symbolic import classify_coin_machine_region


def test_region_below_10():
    assert classify_coin_machine_region(1, 9) == "CLOSED_F"


def test_region_between_10_and_99():
    assert classify_coin_machine_region(10, 99) == "CLOSED_T"


def test_region_above_100():
    assert classify_coin_machine_region(100, 9999) == "OPEN"


def test_region_with_no_success():
    assert classify_coin_machine_region(101, 999) == "CLOSED_F"


def test_region_with_success():
    assert classify_coin_machine_region(100, 1000) == "OPEN"
