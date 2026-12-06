import pytest
from part2 import (
    build_connections_map,
    layout_grid,
    match_grid_to_placement
)


@pytest.fixture
def example() -> list[str]:
    with open("example.txt") as f:
        return list(f)


def test_layout_grid(example):
    connections = build_connections_map(example)
    grid = layout_grid(connections)

    assert grid == [[2, 5, 7], [9, 6, 8], [4, 1, 3]]


def test_match_grid_to_placement(example):
    connections = build_connections_map(example)
    grid = layout_grid(connections)
    grid, coordinates = match_grid_to_placement(
        grid,
        {1: (11, 20), 2: (10, 22), 3: (12, 20)},
    )

    assert grid == [[4, 1, 3], [9, 6, 8], [2, 5, 7]]
    assert coordinates[1] == (11, 20)
    assert coordinates[2] == (10, 22)
    assert coordinates[3] == (12, 20)
    assert coordinates[4] == (10, 20)
    assert coordinates[7] == (12, 22)

