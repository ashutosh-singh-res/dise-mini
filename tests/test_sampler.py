
from dise.regions import Region
from dise.sampler import sample_region


def test_samples_belong_to_region():
    region = Region(100, 200)

    samples = sample_region(region, 1000)

    assert all(
        region.contains(x)
        for x in samples
    )


def test_sample_count():
    region = Region(1, 100)

    samples = sample_region(region, 500)

    assert len(samples) == 500
