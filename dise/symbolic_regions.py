from dataclasses import dataclass

import z3

from dise.regions import RegionStatus


@dataclass
class SymbolicRegion:
    lower: int
    upper: int
    extra_constraint: object = None
    status: RegionStatus = RegionStatus.OPEN

    def __post_init__(self):
        if self.lower > self.upper:
            raise ValueError("Invalid region: lower > upper")

    @property
    def constraint(self):
        x = z3.Int("x")

        interval_constraint = z3.And(
            x >= self.lower,
            x <= self.upper
        )

        if self.extra_constraint is None:
            return interval_constraint

        return z3.And(
            interval_constraint,
            self.extra_constraint
        )

    @property
    def values(self):
        """Enumerate integers satisfying the region constraint."""
        x = z3.Int("x")
        satisfying_values = []

        for value in range(self.lower, self.upper + 1):
            substituted = z3.substitute(
                self.constraint,
                (x, z3.IntVal(value))
            )

            if z3.is_true(z3.simplify(substituted)):
                satisfying_values.append(value)

        return tuple(satisfying_values)

    @property
    def size(self):
        return len(self.values)

    def mass(self, domain_size):
        if domain_size <= 0:
            raise ValueError("domain_size must be positive")

        return self.size / domain_size

    def split_at(self, boundary):
        if boundary <= self.lower or boundary > self.upper:
            raise ValueError("Boundary must lie inside the region")

        left_region = SymbolicRegion(
            self.lower,
            boundary - 1,
            self.extra_constraint
        )

        right_region = SymbolicRegion(
            boundary,
            self.upper,
            self.extra_constraint
        )

        return left_region, right_region

    def split_by_constraint(self, predicate):
        existing_constraint = (
            self.extra_constraint
            if self.extra_constraint is not None
            else True
        )

        true_region = SymbolicRegion(
            self.lower,
            self.upper,
            z3.And(existing_constraint, predicate)
        )

        false_region = SymbolicRegion(
            self.lower,
            self.upper,
            z3.And(existing_constraint, z3.Not(predicate))
        )

        return true_region, false_region


@dataclass
class SymbolicFrontier:
    regions: list

    def split_region(self, region, boundary):
        if region not in self.regions:
            raise ValueError("Region not found in frontier")

        left_region, right_region = region.split_at(boundary)

        self.regions.remove(region)
        self.regions.extend([left_region, right_region])

        return left_region, right_region

    def split_region_by_constraint(self, region, predicate):
        if region not in self.regions:
            raise ValueError("Region not found in frontier")

        true_region, false_region = region.split_by_constraint(predicate)

        self.regions.remove(region)

        if true_region.size > 0:
            self.regions.append(true_region)

        if false_region.size > 0:
            self.regions.append(false_region)

        return true_region, false_region