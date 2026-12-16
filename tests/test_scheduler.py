
from dise.scheduler import choose_action
from dise.regions import Region


def test_initial_region_is_refined():
    region = Region(1, 9999)

    assert choose_action(region, 0) == "REFINE"


def test_region_is_sampled_when_uncertainty_is_high():
    region = Region(100, 9999)

    assert choose_action(
        region,
        sample_count=100,
        refinement_priority=0.01
    ) == "SAMPLE"


def test_region_is_refined_after_sample_limit():
    region = Region(100, 9999)

    assert choose_action(
        region,
        sample_count=1000
    ) == "REFINE"
