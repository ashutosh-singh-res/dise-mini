
import z3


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
