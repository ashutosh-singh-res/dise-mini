
import numpy as np


def monte_carlo_estimate(
    program,
    property_fn,
    lower,
    upper,
    num_samples=100_000,
    delta=0.05
):
    samples = np.random.randint(
        lower,
        upper + 1,
        size=num_samples
    )

    outputs = [program(x) for x in samples]

    successes = np.array([
        property_fn(output)
        for output in outputs
    ])

    estimate = np.mean(successes)

    # Hoeffding confidence interval
    radius = np.sqrt(
        np.log(2 / delta) / (2 * num_samples)
    )

    lower_bound = max(0, estimate - radius)
    upper_bound = min(1, estimate + radius)

    return estimate, lower_bound, upper_bound
