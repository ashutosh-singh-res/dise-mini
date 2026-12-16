
import numpy as np


def sample_region(region, num_samples=1):
    """
    Uniformly sample integers from a region,
    including both endpoints.
    """
    return np.random.randint(
        region.lower,
        region.upper + 1,
        size=num_samples
    )
