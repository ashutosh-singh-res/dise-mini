
from dise.predicate_regions import (
    PredicateRegion,
    PredicateFrontier,
    RegionStatus,
)

from dise.adaptive import refine_region


def adaptive_dise_estimate(lower=1, upper=9999):
    domain = frozenset(range(lower, upper + 1))

    def property_fn(x):
        return (10 <= x < 100) or (x % 1000 == 0)

    frontier = PredicateFrontier([
        PredicateRegion(domain)
    ])

    initial_region = frontier.regions[0]

    # First branch: x < 10
    _, remaining = refine_region(
        frontier,
        initial_region,
        lambda x: x < 10,
        property_fn
    )

    # Second branch: x < 100
    _, remaining = refine_region(
        frontier,
        remaining,
        lambda x: x < 100,
        property_fn
    )

    # Third branch: x % 1000 == 0
    refine_region(
        frontier,
        remaining,
        lambda x: x % 1000 == 0,
        property_fn
    )

    # Calculate total reliability
    estimate = 0.0
    results = []

    domain_size = upper - lower + 1

    for region in frontier.regions:
        mass = region.mass(domain_size)

        if region.status == RegionStatus.CLOSED_T:
            contribution = mass
        else:
            contribution = 0.0

        estimate += contribution

        results.append({
            "size": region.size,
            "status": region.status.value,
            "mass": mass,
            "contribution": contribution
        })

    return estimate, results
