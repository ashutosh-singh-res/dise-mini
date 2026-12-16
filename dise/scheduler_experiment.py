
import math
import numpy as np

from dise.predicate_regions import (
    PredicateRegion,
    PredicateFrontier,
    RegionStatus,
)

from dise.scheduler import choose_scheduled_action

def coin_property(x):
    return (10 <= x < 100) or (x % 1000 == 0)


def classify_region(region):
    """Teaching implementation using exhaustive classification."""
    outcomes = {coin_property(x) for x in region.values}

    if outcomes == {True}:
        region.status = RegionStatus.CLOSED_T
    elif outcomes == {False}:
        region.status = RegionStatus.CLOSED_F
    else:
        region.status = RegionStatus.OPEN


def split_and_classify(frontier, region, predicate):
    true_region, false_region = region.split(predicate)

    frontier.regions.remove(region)

    for child in (true_region, false_region):
        if child.size > 0:
            classify_region(child)
            frontier.regions.append(child)

    return true_region, false_region


def run_experiment(max_refinements, num_samples=100_000, delta=0.05):
    lower, upper = 1, 9999
    domain_size = upper - lower + 1

    initial = PredicateRegion(frozenset(range(lower, upper + 1)))
    frontier = PredicateFrontier([initial])

    # Resolve the first two branches.
    _, remaining = split_and_classify(
        frontier, initial, lambda x: x < 10
    )

    _, remaining = split_and_classify(
        frontier, remaining, lambda x: x < 100
    )

    # The remaining region contains both successes and failures.
    assert remaining.status == RegionStatus.OPEN

    sample_count = 0
    success_count = 0
    conditional_estimate = 0.0
    radius = 0.0

    
    # Ask the scheduler to choose the next action.
    refinements_used = 2
    has_predicate = True

    action = choose_scheduled_action(
        refinements_used,
        max_refinements,
        has_predicate,
    )

    if action == "REFINE":
        # Split on the modulo branch predicate.
        split_and_classify(
            frontier,
            remaining,
            lambda x: x % 1000 == 0
        )

    else:
        # Sample conditionally and retain the observations.
        rng = np.random.default_rng()

        samples = rng.choice(
            list(remaining.values),
            size=num_samples,
            replace=True,
        )

        success_count = sum(coin_property(int(x)) for x in samples)
        sample_count = len(samples)

        conditional_estimate = success_count / sample_count

        # Fixed-sample Hoeffding radius.
        radius = math.sqrt(
            math.log(2 / delta) / (2 * sample_count)
        )

    # Combine the contributions of all regions.
    estimate = 0.0
    total_radius = 0.0
    domain_results = []

    for region in frontier.regions:
        mass = region.mass(domain_size)

        if region.status == RegionStatus.CLOSED_T:
            contribution = mass

        elif region.status == RegionStatus.CLOSED_F:
            contribution = 0.0

        else:
            # The sampled OPEN region contributes its estimated
            # conditional success probability times its mass.
            contribution = mass * conditional_estimate
            total_radius += mass * radius

        estimate += contribution

        domain_results.append({
            "size": region.size,
            "status": region.status.value,
            "mass": mass,
            "contribution": contribution,
        })

    lower_bound = max(0.0, estimate - total_radius)
    upper_bound = min(1.0, estimate + total_radius)

    return {
        "max_refinements": max_refinements,
        "action": action,
        "estimate": estimate,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "sample_count": sample_count,
        "success_count": success_count,
        "regions": domain_results,
    }
