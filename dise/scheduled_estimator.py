
import numpy as np

from dise.predicate_regions import (
    PredicateRegion,
    PredicateFrontier,
    RegionStatus,
)

from dise.scheduler import choose_action


def scheduled_estimate(
    lower=1,
    upper=9999,
    num_samples=100_000,
    delta=0.05,
):
    domain = frozenset(range(lower, upper + 1))
    domain_size = len(domain)

    def property_fn(x):
        return (10 <= x < 100) or (x % 1000 == 0)

    frontier = PredicateFrontier([
        PredicateRegion(domain)
    ])

    # These are candidate branch predicates.
    predicates = [
        lambda x: x < 10,
        lambda x: x < 100,
        lambda x: x % 1000 == 0,
    ]

    sample_counts = {}
    total_samples = 0

    while True:
        open_regions = [
            r for r in frontier.regions
            if r.status == RegionStatus.OPEN
        ]

        if not open_regions:
            break

        region = max(open_regions, key=lambda r: r.size)
        sample_count = sample_counts.get(id(region), 0)

        action = choose_action(
            region,
            sample_count,
            max_samples=num_samples,
            delta=delta,
        )

        if action == "REFINE":
            predicate = next(
                (p for p in predicates
                 if len({p(x) for x in region.values}) > 1),
                None,
            )

            if predicate is None:
                region.status = RegionStatus.CLOSED_F
                continue

            true_region, false_region = region.split(predicate)

            frontier.regions.remove(region)

            for child in (true_region, false_region):
                if child.size == 0:
                    continue

                outcomes = {property_fn(x) for x in child.values}

                if outcomes == {True}:
                    child.status = RegionStatus.CLOSED_T
                elif outcomes == {False}:
                    child.status = RegionStatus.CLOSED_F
                else:
                    child.status = RegionStatus.OPEN

                frontier.regions.append(child)

        else:
            samples = np.random.choice(
                list(region.values),
                size=num_samples,
            )

            successes = sum(property_fn(x) for x in samples)

            sample_counts[id(region)] = (
                sample_count + num_samples
            )

            total_samples += num_samples

            # We have now collected samples, but the region
            # remains OPEN. Sampling alone does not prove
            # that the property is constant.
            break

    estimate = 0.0

    for region in frontier.regions:
        mass = region.mass(domain_size)

        if region.status == RegionStatus.CLOSED_T:
            estimate += mass

        elif region.status == RegionStatus.OPEN:
            # No contribution is claimed for an unresolved
            # region in this simplified version.
            pass

    return estimate, total_samples, frontier
