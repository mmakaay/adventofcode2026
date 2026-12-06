import pytest
from part1 import (
    build_connections_map,
    trace_circumference,
    find_midpoint,
)


@pytest.fixture
def example() -> list[str]:
    with open("example.txt") as f:
        return list(f)


def test_build_connections_map(example):
    connections = build_connections_map(example)

    assert connections == {
        7: {8, 5},
        8: {3, 6, 7},
        6: {8, 9, 5, 1},
        9: {2, 4, 6},
        1: {3, 4, 6},
        4: {1, 9},
        5: {2, 6, 7},
        2: {9, 5},
        3: {8, 1},
    }


def test_trace_circumference_for_1x1_grid():
    connections = {1: set()}

    circumference, connections = trace_circumference(connections)

    assert circumference == [1]
    assert connections == {}


def test_trace_circumference(example):
    connections = build_connections_map(example)

    circumference, connections = trace_circumference(connections)

    assert circumference == [2, 9, 4, 1, 3, 8, 7, 5]
    assert connections == {6: set()}


def test_find_midpoint(example):
    connections = build_connections_map(example)
    midpoint = find_midpoint(connections)
    
    assert midpoint == 6
