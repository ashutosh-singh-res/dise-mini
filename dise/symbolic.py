
import z3

from dise.symbolic_regions import SymbolicRegion
from dise.regions import RegionStatus

def classify_coin_machine_region(lower, upper):
    """
    Classify an integer interval for coin_machine.

    Returns:
        CLOSED_T: property is true everywhere.
        CLOSED_F: property is false everywhere.
        OPEN: property is not constant over the region.
    """

    x = z3.Int("x")

    # The region constraints
    region = z3.And(x >= lower, x <= upper)

    # Property is true when coin_machine(x) == 1
    property_true = z3.Or(
        z3.And(x >= 10, x < 100),
        z3.And(x >= 100, x <= upper, x % 1000 == 0)
    )

    solver = z3.Solver()

    # Is there an input in this region where property is false?
    solver.push()
    solver.add(region)
    solver.add(z3.Not(property_true))
    has_false = solver.check() == z3.sat
    solver.pop()

    # Is there an input in this region where property is true?
    solver.push()
    solver.add(region)
    solver.add(property_true)
    has_true = solver.check() == z3.sat
    solver.pop()

    if has_true and not has_false:
        return "CLOSED_T"

    if has_false and not has_true:
        return "CLOSED_F"

    return "OPEN"


def classify_coin_machine_values(values):
    """
    Classify a finite set of integer inputs using Z3.
    """

    if not values:
        raise ValueError("Cannot classify an empty region")

    x = z3.Int("x")

    # Encode membership in the region.
    region = z3.Or(
        *[x == value for value in values]
    )

    # Encode the coin_machine correctness property.
    property_true = z3.Or(
        z3.And(x >= 10, x < 100),
        z3.And(x >= 100, x % 1000 == 0)
    )

    solver = z3.Solver()

    # Check whether a counterexample exists.
    solver.add(region, z3.Not(property_true))
    has_false = solver.check() == z3.sat

    solver.reset()

    # Check whether a satisfying input exists.
    solver.add(region, property_true)
    has_true = solver.check() == z3.sat

    if has_true and not has_false:
        return "CLOSED_T"

    if has_false and not has_true:
        return "CLOSED_F"

    return "OPEN"

def classify_symbolic_region(region):
    x = z3.Int("x")

    property_true = z3.Or(
        z3.And(x >= 10, x < 100),
        z3.And(x >= 100, x % 1000 == 0)
    )

    solver = z3.Solver()

    # Check whether a counterexample exists.
    solver.add(region.constraint, z3.Not(property_true))
    has_false = solver.check() == z3.sat

    solver.reset()

    # Check whether a satisfying input exists.
    solver.add(region.constraint, property_true)
    has_true = solver.check() == z3.sat

    if has_true and not has_false:
        region.status = RegionStatus.CLOSED_T

    elif has_false and not has_true:
        region.status = RegionStatus.CLOSED_F

    else:
        region.status = RegionStatus.OPEN

    return region.status