
import numpy as np

from dise.regions import Region, RegionStatus, Frontier
from dise.symbolic import classify_coin_machine_region
from dise.sampler import sample_region
from dise.programs import coin_machine, coin_property


def symbolic_partition(lower, upper):
    frontier = Frontier(Region(lower, upper))

    region = frontier.regions[0]
    frontier.split_region(region, 10)

    region = frontier.regions[-1]
    frontier.split_region(region, 100)

    for region in frontier.regions:
        status = classify_coin_machine_region(
            region.lower,
            region.upper
        )
        region.status = RegionStatus[status]

    return frontier



def dise_estimate(
    lower=1,
    upper=9999,
    num_samples=100_000,
    delta=0.05
):
    frontier = symbolic_partition(lower, upper)

    estimate = 0.0
    total_radius = 0.0
    results = []

    for region in frontier.regions:

        mass = region.mass(upper - lower + 1)

        success_count = 0
        sample_count = 0
        conditional_estimate = 0.0
        radius = 0.0

        if region.status == RegionStatus.CLOSED_T:
            contribution = mass

        elif region.status == RegionStatus.CLOSED_F:
            contribution = 0.0

        else:
            samples = sample_region(region, num_samples)

            successes = [
                coin_property(coin_machine(x))
                for x in samples
            ]

            success_count = sum(successes)
            sample_count = len(successes)

            conditional_estimate = success_count / sample_count

            contribution = mass * conditional_estimate

            # Hoeffding confidence radius
            radius = np.sqrt(
                np.log(2 / delta) / (2 * sample_count)
            )

            total_radius += mass * radius

        estimate += contribution

        results.append({
            "region": (region.lower, region.upper),
            "status": region.status.value,
            "mass": mass,
            "contribution": contribution,
            "sample_count": sample_count,
            "success_count": success_count,
            "conditional_estimate": conditional_estimate,
            "radius": radius
        })

    lower_bound = max(0.0, estimate - total_radius)
    upper_bound = min(1.0, estimate + total_radius)

    return estimate, lower_bound, upper_bound, results
