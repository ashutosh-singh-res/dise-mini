import math


def hoeffding_radius(sample_count, delta):
    """
    Calculate the two-sided Hoeffding confidence radius.

    For independent Bernoulli samples, the radius is:

        sqrt(log(2 / delta) / (2 * sample_count))
    """
    if sample_count <= 0:
        raise ValueError("sample_count must be positive")

    if not 0 < delta < 1:
        raise ValueError("delta must lie strictly between 0 and 1")

    return math.sqrt(
        math.log(2 / delta) / (2 * sample_count)
    )


def hoeffding_interval(success_count, sample_count, delta):
    """Return a Hoeffding confidence interval for a Bernoulli mean."""
    if not 0 <= success_count <= sample_count:
        raise ValueError("success_count must lie between 0 and sample_count")

    estimate = success_count / sample_count
    radius = hoeffding_radius(sample_count, delta)

    lower = max(0.0, estimate - radius)
    upper = min(1.0, estimate + radius)

    return lower, upper