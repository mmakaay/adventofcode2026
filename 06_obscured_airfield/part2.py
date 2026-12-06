#!/usr/bin/env python3

import sys
from collections.abc import Iterator, Iterable
from copy import deepcopy
from math import isqrt

Light= int
Connections = dict[Light, set[Light]]
Grid = list[list[Light]]
Coordinate = tuple[int, int]
Coordinates = dict[Light, Coordinate]


def main():
    connections = read_connections_map()
    grid = layout_grid(connections)
    placement = get_placement_requirements(connections)
    grid, coordinates = match_grid_to_placement(grid, placement)

    light = 7 if is_example(connections) else 2026
    coordinate = coordinates[light] 
    print(f"{coordinate[0]},{coordinate[1]}")


def read_connections_map() -> Connections:
    return build_connections_map(sys.stdin)


def build_connections_map(instructions: Iterable[str]) -> Connections:
    connections: Connections = {}
    for instruction in instructions:
        light, *connected_to = map(int, instruction.replace("-", ",").split(","))
        for to in connected_to:
            connections.setdefault(light, set()).add(to)
            connections.setdefault(to, set()).add(light)

    return connections


def layout_grid(connections: Connections) -> Grid:
    # The strategy is to start at one corner, and fill the positions in
    # the grid in a spiraling pattern towards the center.

    # Initialize a grid of the correct size.
    size = isqrt(len(connections))
    grid = [[0] * size for _ in range(size)]

    # Initialize a clockwise spiraling movement.
    directions = ((1, 0), (0, 1), (-1, 0), (0, -1))
    direction = 0
    x, y = 0, 0

    def is_straight(prev: Light, current: Light, candidate: Light) -> bool:
        """
        True if prev → current → candidate is a straight line, not a turn.

        Checked by looking at the shared neightbour lights for the previous
        and next candidate light. When going straight, the current light is
        the only shared light between the two. Otherwise, it is a turn.

        a--b--c--d   straight:
        |  |  |  |   a -> (b) -> c: a={b,h} c={b,d,f} a&c={b}
        h--g--f--e   b -> (c) -> d: b={a,b,c} d={c,d} b&d={c}
        |  |  |  |   turn:
        i--j--k--l   a -> (b) -> g: a={b,h} g={b,h,f} a&g={b,h}
                     c -> (d) -> e: c={b,d,f} e={d,f} c&f={d,f}
        """
        shared_neighbours = connections[prev] & connections[candidate]
        return shared_neighbours == {current}

    def pick_corner() -> Light:
        """
        Pick a corner to start the spiraling at.

        Corners have a connection count of 2. We use property to pick a
        corner to start our spiral at.
        """
        return min(
            light
            for light, neighbours in connections.items()
            if len(neighbours) == 2
        )

    prev: Light | None = None
    current: Light = pick_corner()
    visited: set[Light] = {current}

    while True:
        grid[y][x] = current

        options = connections[current] - visited
        if not options:  # spiral complete
            return grid

        # Go straight if possible, else turn.
        if prev is not None:
            straight = {l for l in options if is_straight(prev, current, l)}
            if straight:
                options = straight
            else:
                direction = (direction + 1) % 4

        dx, dy = directions[direction]
        x, y = x + dx, y + dy
        prev, current = current, min(options)
        visited.add(current)

    return grid


def is_example(connections: Connections) -> bool:
    return len(connections) == 9


def get_placement_requirements(connections: Connections) -> Coordinates:
    if is_example(connections):
        return {1: (11, 20), 2: (10, 22), 3: (12, 20)}

    return {1: (47, 30), 2: (29, 59), 3: (56, 35)}


def match_grid_to_placement(grid: Grid, placement: Coordinates) -> tuple[Grid,  Coordinates]:
    # We could either be smart about how to transform the grid into a
    # matching grid, but much simpler (and good enough for the grid size
    # that we're working with) is trying all possible orientations and
    # picking the one that fits.

    def generate_candidates(grid: Grid) -> Iterator[Grid]:
        for _ in range(4):
            yield grid  # the  grid as-is
            yield [list(row) for row in zip(*grid)]  # flipped grid
            grid = [list(row) for row in zip(*grid[::-1])]  # rotate 90 degrees 

    def as_coordinates(grid: Grid) -> Coordinates:
        return {
            light: (x, y)
            for y, row in enumerate(grid)
            for x, light in enumerate(row)
        }

    for candidate in generate_candidates(grid):
        # Find the offset between each placement requirement and the actual
        # lights in the candidate grid.
        coordinates = as_coordinates(candidate)
        offsets = {
            (tx - coordinates[light][0], ty - coordinates[light][1])
            for light, (tx, ty) in placement.items()
        }

        # When the grid orientation matches the placement requirements,
        # then the offset will be the same for each inspected light.
        if len(offsets) == 1:
            # Correct orientation found. Transpose the coordinates to
            # the placement coordinate system.
            dx, dy = offsets.pop()
            coordinates = {
                light: (x + dx, y + dy)
                for light, (x, y) in coordinates.items()
            }
            return candidate, coordinates

    # Should not happen, this is Advent of Code and the world is perfect.    
    raise ValueError("No grid orientation matches the placement requirements")


if __name__ == "__main__":
    main()
