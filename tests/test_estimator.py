from dise.programs import coin_machine, coin_property
from dise.estimator import monte_carlo_estimate


def test_monte_carlo_estimate():
    estimate, lower, upper = monte_carlo_estimate(
        program=coin_machine,
        property_fn=coin_property,
        lower=1,
        upper=9999,
        num_samples=100_000,
        delta=0.05
    )

    assert 0 <= estimate <= 1
    assert 0 <= lower <= upper <= 1
    assert lower <= estimate <= upper


from dise.regions import Region, RegionStatus


def test_region_size():
    region = Region(10, 99)
    assert region.size == 90


def test_region_mass():
    region = Region(10, 99)
    assert abs(region.mass() - 90 / 9999) < 1e-12


def test_region_split():
    region = Region(1, 9999)
    left, right = region.split(10)

    assert (left.lower, left.upper) == (1, 9)
    assert (right.lower, right.upper) == (10, 9999)

    assert left.size + right.size == region.size


def test_region_status():
    region = Region(1, 100)
    assert region.status == RegionStatus.OPEN