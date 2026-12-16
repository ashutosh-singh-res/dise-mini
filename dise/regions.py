
from dataclasses import dataclass
from enum import Enum


class RegionStatus(Enum):
    OPEN = "OPEN"
    CLOSED_T = "CLOSED_T"
    CLOSED_F = "CLOSED_F"


@dataclass
class Region:
    lower: int
    upper: int
    status: RegionStatus = RegionStatus.OPEN

    def __post_init__(self):
        if self.lower > self.upper:
            raise ValueError("Invalid region: lower > upper")

    @property
    def size(self):
        return self.upper - self.lower + 1

    def contains(self, x):
        return self.lower <= x <= self.upper

    def mass(self, domain_size=9999):
        return self.size / domain_size

    def split(self, threshold):
        """
        Split [lower, upper] into:
        [lower, threshold - 1]
        [threshold, upper]
        """
        if not self.lower < threshold <= self.upper:
            raise ValueError("Invalid splitting threshold")

        left = Region(self.lower, threshold - 1)
        right = Region(threshold, self.upper)

        return left, right



class Frontier:
    def __init__(self, initial_region):
        self.regions = [initial_region]

    def split_region(self, region, threshold):
        if region not in self.regions:
            raise ValueError("Region not found in frontier")

        left, right = region.split(threshold)

        self.regions.remove(region)
        self.regions.extend([left, right])

        return left, right

    def total_size(self):
        return sum(region.size for region in self.regions)

    def get_open_regions(self):
        return [
            region for region in self.regions
            if region.status == RegionStatus.OPEN
        ]
