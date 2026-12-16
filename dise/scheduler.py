
import math


def choose_action(
    region,
    sample_count,
    max_samples=1000,
    refinement_priority=0.01,
    delta=0.05
):
    """
    Choose between sampling and refinement.

    A large region with little sampling is a candidate
    for refinement. Otherwise, sample it.
    """

    if sample_count >= max_samples:
        return "REFINE"

    if sample_count == 0:
        return "REFINE"

    mass = region.mass(9999)

    uncertainty = math.sqrt(
        math.log(2 / delta) / (2 * sample_count)
    )

    weighted_uncertainty = mass * uncertainty

    if weighted_uncertainty > refinement_priority:
        return "SAMPLE"

    return "REFINE"



def choose_scheduled_action(
    refinements_used,
    max_refinements,
    has_predicate,
):
    if has_predicate and refinements_used < max_refinements:
        return "REFINE"

    return "SAMPLE"
