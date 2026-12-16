
from dise.predicate_regions import (
    PredicateRegion,
    PredicateFrontier,
    RegionStatus,
)

from dise.adaptive import refine_region


def test_adaptive_refinement():
    region = PredicateRegion(frozenset(range(1, 10000)))
    frontier = PredicateFrontier([region])

    # Our property: x is successful if
    # x is between 10 and 99, or divisible by 1000.
    def property_fn(x):
        return 10 <= x < 100 or x % 1000 == 0

    # First classify the initial region.
    region.status = RegionStatus.OPEN

    # Refine using the first branch predicate.
    left, right = refine_region(
        frontier,
        region,
        lambda x: x < 10,
        property_fn
    )

    assert left.status == RegionStatus.CLOSED_F
    assert right.status == RegionStatus.OPEN

    # Refine the remaining OPEN region using
    # the second branch predicate.
    true_region, remaining = refine_region(
        frontier,
        right,
        lambda x: x < 100,
        property_fn
    )

    assert true_region.status == RegionStatus.CLOSED_T
    assert remaining.status == RegionStatus.OPEN

    # Refine the remaining region using modulo.
    divisible, not_divisible = refine_region(
        frontier,
        remaining,
        lambda x: x % 1000 == 0,
        property_fn
    )

    assert divisible.status == RegionStatus.CLOSED_T
    assert not_divisible.status == RegionStatus.CLOSED_F
