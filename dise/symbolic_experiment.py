import numpy as np
import z3
from dise.confidence import hoeffding_radius
from dise.symbolic_regions import SymbolicRegion, SymbolicFrontier
from dise.symbolic import classify_symbolic_region
from dise.predicate_regions import RegionStatus
from dise.scheduler import choose_scheduled_action


DOMAIN_SIZE = 9999


def coin_property(value):
    """Return whether the program satisfies the property for an input."""
    return (10 <= value < 100) or (value % 1000 == 0)


def enumerate_region_values(region):
    """Return all integers satisfying the symbolic region constraint."""
    x = z3.Int("x")
    values = []

    for value in range(region.lower, region.upper + 1):
        constraint = z3.simplify(
            z3.substitute(
                region.constraint,
                (x, z3.IntVal(value))
            )
        )

        if z3.is_true(constraint):
            values.append(value)

    return values


def classify_region(region):
    """Classify a symbolic region."""
    return classify_symbolic_region(region)


def split_and_classify(frontier, region, boundary):
    """Split an interval region and classify both resulting regions."""
    left_region, right_region = frontier.split_region(
        region, boundary
    )

    return (
        (left_region, classify_region(left_region)),
        (right_region, classify_region(right_region))
    )


def split_by_predicate_and_classify(frontier, region, predicate):
    """Split a region using a Z3 predicate and classify both children."""
    true_region, false_region = frontier.split_region_by_constraint(
        region, predicate
    )

    return (
        (true_region, classify_region(true_region)),
        (false_region, classify_region(false_region))
    )


def run_experiment(max_refinements, num_samples=100_000,
                   delta=0.05, seed=None):

    if not 0 <= max_refinements <= 3:
        raise ValueError("max_refinements must be between 0 and 3")

    if num_samples <= 0:
        raise ValueError("num_samples must be positive")

    if not 0 < delta < 1:
        raise ValueError("delta must lie strictly between 0 and 1")

    rng = np.random.default_rng(seed)

    # Begin with the complete input domain.
    initial_region = SymbolicRegion(1, DOMAIN_SIZE)
    frontier = SymbolicFrontier([initial_region])

    statuses = {id(initial_region): RegionStatus.OPEN}
    refinements_used = 0

    # The first candidate for refinement is the entire domain.
    current_region = initial_region

    # Refinement 1: split at 10.
    action = choose_scheduled_action(
        refinements_used,
        max_refinements,
        has_predicate=True
    )

    if action == "REFINE":
        left, right = split_and_classify(
            frontier, current_region, 10
        )

        statuses[id(left[0])] = left[1]
        statuses[id(right[0])] = right[1]

        current_region = right[0]
        refinements_used += 1

    # Refinement 2: split the remaining region at 100.
    if action == "REFINE":
        action = choose_scheduled_action(
            refinements_used,
            max_refinements,
            has_predicate=True
        )

        if action == "REFINE":
            left, right = split_and_classify(
                frontier, current_region, 100
            )

            statuses[id(left[0])] = left[1]
            statuses[id(right[0])] = right[1]

            current_region = right[0]
            refinements_used += 1

    # Refinement 3: split using the modulo predicate.
    if action == "REFINE":
        action = choose_scheduled_action(
            refinements_used,
            max_refinements,
            has_predicate=True
        )

        if action == "REFINE":
            x = z3.Int("x")

            true_region, false_region = split_by_predicate_and_classify(
                frontier,
                current_region,
                x % 1000 == 0
            )

            statuses[id(true_region[0])] = true_region[1]
            statuses[id(false_region[0])] = false_region[1]

            refinements_used += 1

    # Collect all unresolved regions.
    open_regions = [
        region
        for region in frontier.regions
        if statuses[id(region)] == RegionStatus.OPEN
    ]

    # Sample every unresolved region.
    sample_count = 0
    success_count = 0
    sample_results = {}

    # Allocate the total failure probability across open regions.
    if open_regions:
        delta_per_region = delta / len(open_regions)

        for region in open_regions:
            available_values = enumerate_region_values(region)

            if not available_values:
                raise ValueError("Cannot sample an empty open region")

            samples = rng.choice(
                available_values,
                size=num_samples,
                replace=True
            )

            successes = sum(
                coin_property(int(value)) for value in samples
            )

            conditional_estimate = successes / num_samples

            conditional_radius = hoeffding_radius(
                num_samples,
                delta_per_region
            )

            sample_results[id(region)] = {
                "estimate": conditional_estimate,
                "radius": conditional_radius
            }

            sample_count += num_samples
            success_count += successes

    # Combine the classified and sampled region contributions.
    estimate = 0.0
    lower_bound = 0.0
    upper_bound = 0.0

    region_results = []

    for region in frontier.regions:
        status = statuses[id(region)]
        region_mass = region.mass(DOMAIN_SIZE)

        if status == RegionStatus.CLOSED_T:
            contribution = region_mass
            lower_contribution = region_mass
            upper_contribution = region_mass

        elif status == RegionStatus.CLOSED_F:
            contribution = 0.0
            lower_contribution = 0.0
            upper_contribution = 0.0

        else:
            result = sample_results[id(region)]

            conditional_estimate = result["estimate"]
            conditional_radius = result["radius"]

            contribution = region_mass * conditional_estimate

            lower_contribution = region_mass * max(
                0.0,
                conditional_estimate - conditional_radius
            )

            upper_contribution = region_mass * min(
                1.0,
                conditional_estimate + conditional_radius
            )

        estimate += contribution
        lower_bound += lower_contribution
        upper_bound += upper_contribution

        region_results.append({
            "size": region.size,
            "status": status.value,
            "mass": region_mass,
            "contribution": contribution
        })

    final_action = "SAMPLE" if open_regions else "REFINE"

    return {
        "max_refinements": max_refinements,
        "refinements_used": refinements_used,
        "action": final_action,
        "estimate": estimate,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "sample_count": sample_count,
        "success_count": success_count,
        "regions": region_results
    }