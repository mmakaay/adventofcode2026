#!/usr/bin/env python3

import sys
from collections.abc import Iterable
from copy import deepcopy

Light= int
Connections = dict[Light, set[Light]]
Grid = list[list[Light]]


def main():
    connections = read_connections_map()
    midpoint = find_midpoint(connections)

    print(midpoint)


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


def trace_circumference(connections: Connections) -> tuple[list[Light], Connections]:
    """
    Walk the outer ring of lights and strip it from `connections`.

    Returns the ring's lights in walking order, and the remaining (inner) connections.
    """
    connections = deepcopy(connections) 

    # Border lights have 2 (corner) or 3 (side) neighbours, inner lights have 4.
    unvisited = {light for light, neighbours in connections.items() if len(neighbours) <= 3}

    # Special case: a 1x1 grid.
    if len(unvisited) == 1:
        return list(unvisited), {}

    # Pick a corner and trace the circumference.
    start = next(light for light in sorted(unvisited) if len(connections[light]) == 2)

    unvisited.remove(start)
    circumference = [start]
    while unvisited:
        next_light = (connections[circumference[-1]] & unvisited).pop()
        unvisited.remove(next_light)
        circumference.append(next_light)

    # Remove the circumference lights from the connections.
    for light in circumference:
        for neighbour in connections.pop(light):
            connections[neighbour].remove(light)

    return circumference, connections


def find_midpoint(connections: Connections) -> Light:
    circumference: list[Light] = []
    while connections:
        circumference, connections = trace_circumference(connections)
    return circumference.pop()


if __name__ == "__main__":
    main()
