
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



from dise.scheduler import choose_scheduled_action


def test_refine_when_budget_is_available():
    assert choose_scheduled_action(0, 2, True) == "REFINE"


def test_sample_when_refinement_budget_is_exhausted():
    assert choose_scheduled_action(2, 2, True) == "SAMPLE"


def test_sample_when_no_predicate_is_available():
    assert choose_scheduled_action(0, 2, False) == "SAMPLE"
