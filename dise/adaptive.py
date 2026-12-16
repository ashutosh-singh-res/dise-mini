
from dise.predicate_regions import (
    PredicateRegion,
    PredicateFrontier,
    RegionStatus,
)


def classify_region(region, property_fn):
    """
    Classify a finite region by checking its elements.

    This is an exhaustive teaching implementation,
    not the symbolic classification used in the paper.
    """
    outcomes = {property_fn(x) for x in region.values}

    if outcomes == {True}:
        region.status = RegionStatus.CLOSED_T

    elif outcomes == {False}:
        region.status = RegionStatus.CLOSED_F

    else:
        region.status = RegionStatus.OPEN

    return region.status


def refine_region(frontier, region, predicate, property_fn):
    """
    Split an OPEN region using a predicate,
    then classify the resulting regions.
    """
    if region.status != RegionStatus.OPEN:
        raise ValueError("Only OPEN regions can be refined")

    true_region, false_region = frontier.split_region(
        region,
        predicate
    )

    for child in (true_region, false_region):
        if child.size > 0:
            classify_region(child, property_fn)

    return true_region, false_region
