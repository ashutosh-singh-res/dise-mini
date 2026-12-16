from dataclasses import dataclass, field

from dise.regions import RegionStatus


@dataclass
class PredicateRegion:
    values: frozenset
    status: RegionStatus = RegionStatus.OPEN

    @property
    def size(self):
        return len(self.values)

    def mass(self, domain_size):
        if domain_size <= 0:
            raise ValueError("domain_size must be positive")

        return self.size / domain_size

    def split(self, predicate):
        true_values = frozenset(
            x for x in self.values if predicate(x)
        )

        false_values = self.values - true_values

        true_region = PredicateRegion(true_values)
        false_region = PredicateRegion(false_values)

        return true_region, false_region


@dataclass
class PredicateFrontier:
    regions: list = field(default_factory=list)

    def split_region(self, region, predicate):
        if region not in self.regions:
            raise ValueError("Region not found in frontier")

        true_region, false_region = region.split(predicate)

        self.regions.remove(region)

        if true_region.size > 0:
            self.regions.append(true_region)

        if false_region.size > 0:
            self.regions.append(false_region)

        return true_region, false_region