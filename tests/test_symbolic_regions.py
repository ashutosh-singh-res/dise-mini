import pytest
import z3
from dise.symbolic_regions import SymbolicRegion, SymbolicFrontier
from dise.symbolic import classify_symbolic_region
from dise.predicate_regions import RegionStatus

def test_region_size():
    region = SymbolicRegion(1, 100)
    assert region.size == 100


def test_region_mass():
    region = SymbolicRegion(1, 100)
    assert region.mass(1000) == 0.1


def test_region_constraint():
    region = SymbolicRegion(10, 99)

    solver = __import__("z3").Solver()
    solver.add(region.constraint)

    assert solver.check() == __import__("z3").sat


def test_split_at_boundary():
    region = SymbolicRegion(1, 100)
    left, right = region.split_at(40)

    assert left.lower == 1
    assert left.upper == 39

    assert right.lower == 40
    assert right.upper == 100

    assert left.size + right.size == region.size


def test_invalid_split():
    region = SymbolicRegion(1, 100)

    with pytest.raises(ValueError):
        region.split_at(1)

def test_region_classified_closed_false():
    region = SymbolicRegion(1, 9)
    assert classify_symbolic_region(region) == RegionStatus.CLOSED_F


def test_region_classified_closed_true():
    region = SymbolicRegion(10, 99)
    assert classify_symbolic_region(region) == RegionStatus.CLOSED_T


def test_region_classified_open():
    region = SymbolicRegion(100, 9999)
    assert classify_symbolic_region(region) == RegionStatus.OPEN


def test_frontier_split():
    initial_region = SymbolicRegion(1, 100)
    frontier = SymbolicFrontier([initial_region])

    left, right = frontier.split_region(initial_region, 40)

    assert len(frontier.regions) == 2
    assert left == SymbolicRegion(1, 39)
    assert right == SymbolicRegion(40, 100)


def test_frontier_rejects_unknown_region():
    initial_region = SymbolicRegion(1, 100)
    another_region = SymbolicRegion(101, 200)

    frontier = SymbolicFrontier([initial_region])

    with pytest.raises(ValueError):
        frontier.split_region(another_region, 150)

def test_symbolic_region_classification_after_split():
    region = SymbolicRegion(100, 9999)
    left, right = region.split_at(1000)

    assert classify_symbolic_region(left) == RegionStatus.CLOSED_F
    assert classify_symbolic_region(right) == RegionStatus.OPEN

def test_region_with_modulo_constraint_closed_true():
    x = z3.Int("x")

    region = SymbolicRegion(
        100,
        9999,
        extra_constraint=(x % 1000 == 0),
    )

    assert classify_symbolic_region(region) == RegionStatus.CLOSED_T


def test_region_with_non_modulo_constraint_closed_false():
    x = z3.Int("x")

    region = SymbolicRegion(
        100,
        9999,
        extra_constraint=(x % 1000 != 0),
    )

    assert classify_symbolic_region(region) == RegionStatus.CLOSED_F

def test_unconstrained_region_size():
    region = SymbolicRegion(100, 199)
    assert region.size == 100


def test_constrained_region_size():
    x = z3.Int("x")

    region = SymbolicRegion(
        100,
        9999,
        extra_constraint=(x % 1000 == 0),
    )

    assert region.size == 9

def test_frontier_split_by_constraint():
    x = z3.Int("x")

    region = SymbolicRegion(100, 9999)
    frontier = SymbolicFrontier([region])

    true_region, false_region = frontier.split_region_by_constraint(
        region,
        x % 1000 == 0,
    )

    assert true_region.size == 9
    assert false_region.size == 9891
    assert len(frontier.regions) == 2

    assert true_region.size + false_region.size == region.size

def test_invalid_symbolic_region():
    with pytest.raises(ValueError):
        SymbolicRegion(100, 1)


def test_symbolic_region_values():
    region = SymbolicRegion(10, 15)

    assert region.values == (10, 11, 12, 13, 14, 15)


def test_constrained_symbolic_region_values():
    x = z3.Int("x")
    region = SymbolicRegion(
        100, 9999,
        extra_constraint=(x % 1000 == 0)
    )

    assert region.values == (
        1000, 2000, 3000, 4000, 5000,
        6000, 7000, 8000, 9000
    )


def test_empty_constrained_region():
    x = z3.Int("x")
    region = SymbolicRegion(
        101, 999,
        extra_constraint=(x % 1000 == 0)
    )

    assert region.values == ()
    assert region.size == 0


def test_symbolic_split_preserves_constraint():
    x = z3.Int("x")
    region = SymbolicRegion(
        100, 9999,
        extra_constraint=(x % 1000 == 0)
    )

    left, right = region.split_at(5000)

    assert left.values == (1000, 2000, 3000, 4000)
    assert right.values == (5000, 6000, 7000, 8000, 9000)

    assert left.size + right.size == region.size


def test_symbolic_constraint_split_is_disjoint():
    x = z3.Int("x")
    region = SymbolicRegion(100, 9999)

    true_region, false_region = region.split_by_constraint(
        x % 1000 == 0
    )

    assert set(true_region.values).isdisjoint(
        set(false_region.values)
    )

    assert (
        set(true_region.values) | set(false_region.values)
        == set(region.values)
    )


def test_symbolic_region_mass_rejects_invalid_domain():
    region = SymbolicRegion(1, 10)

    with pytest.raises(ValueError):
        region.mass(0)