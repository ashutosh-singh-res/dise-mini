
from dise.predicate_regions import (
    PredicateRegion,
    PredicateFrontier,
)


def test_predicate_split():
    region = PredicateRegion(frozenset(range(1, 10000)))

    frontier = PredicateFrontier([region])

    true_region, false_region = frontier.split_region(
        region,
        lambda x: x % 1000 == 0
    )

    assert true_region.size == 9
    assert false_region.size == 9990

    assert true_region.size + false_region.size == 9999


def test_predicate_mass():
    region = PredicateRegion(frozenset(range(1, 10000)))

    true_region, _ = region.split(lambda x: x % 1000 == 0)

    assert true_region.mass(9999) == 9 / 9999
