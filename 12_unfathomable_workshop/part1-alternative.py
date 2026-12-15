#!/usr/bin/env python3
"""
Ungolfed version of golf2.py.

The main idea from the golf: a mundane map is just another grid of
child rooms, where every child is a single cell:

- an open cell "." is a tiny room whose four doors all connect at no cost;
- a wall cell "#" is a tiny room without any routes through it.

Stepping from one child into the next costs 1, both between cells and
between rooms. So the same search turns a mundane map into door-to-door
routes (level 0), and turns a recursive grid of level N-1 rooms into
the routes of a level N room.
"""

from dataclasses import dataclass
import heapq
import sys
from typing import Literal

X = int
Y = int
XY = tuple[X, Y]
Name = str
Grid = list[str]  # A grid of child names: room names or "." / "#".
Cost = int
Heading = Literal["N", "E", "S", "W"]

# A door on the given side of the child at the given position in a grid.
Door = tuple[XY, Heading]

# The cheapest cost from one door of a room to another of its doors.
# A missing entry means there is no route.
Routes = dict[tuple[Heading, Heading], Cost]

# The routes of every child type, at a single recursion level.
RoutesPerChild = dict[Name, Routes]

HEADINGS: list[Heading] = ["N", "E", "S", "W"]
DIRECTIONS: dict[Heading, XY] = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
OPPOSITE: dict[Heading, Heading] = {"N": "S", "E": "W", "S": "N", "W": "E"}

# The two kinds of single-cell children in a mundane map.
CELLS: RoutesPerChild = {
    ".": {(a, b): 0 for a in HEADINGS for b in HEADINGS},
    "#": {},
}

EXPANSIONS = 8


@dataclass(frozen=True)
class Room:
    """A room type as defined in the schematic."""
    name: Name
    recursive: Grid
    mundane: Grid

Rooms = dict[Name, Room]


def main():
    rooms = read_rooms()

    # Level 0: the mundane maps, built from single cells.
    routes = {
        name: find_routes(room.mundane, CELLS)
        for name, room in rooms.items()
    }

    # The start map is level 1 (T's recursive grid, filled with mundane
    # rooms). Every expansion adds one level on top of that.
    for _ in range(1 + EXPANSIONS):
        routes = {
            name: find_routes(room.recursive, routes)
            for name, room in rooms.items()
        }

    print(routes["T"]["W", "E"])


def read_rooms() -> Rooms:
    """
    The input repeats three sections per room: the name line, the
    recursive grid and the mundane map.
    """
    sections = [section.split() for section in sys.stdin.read().split("\n\n")]
    rooms: Rooms = {}
    for header, recursive, mundane in zip(*[iter(sections)] * 3):
        name = header[1].strip('":')  # The header is: Room "T":
        rooms[name] = Room(name=name, recursive=recursive, mundane=mundane)
    return rooms


def door_positions(size: int) -> dict[Heading, XY]:
    """The children holding the outer doors: the middle of each side."""
    center = size // 2
    return {
        "N": (center, 0),
        "E": (size - 1, center),
        "S": (center, size - 1),
        "W": (0, center),
    }


def find_routes(grid: Grid, child_routes: RoutesPerChild) -> Routes:
    """
    Compute the routes between the outer doors of a room that consists
    of the given grid of children.

    The outer door on a side is that same side's door of the middle
    child on that side, e.g. the N door is the N door of the top
    middle child.
    """
    children: dict[XY, Routes] = {
        (x, y): child_routes[child]
        for y, row in enumerate(grid)
        for x, child in enumerate(row)
    }
    outer_doors: dict[Heading, Door] = {
        side: (position, side)
        for side, position in door_positions(len(grid)).items()
    }

    routes: Routes = {}
    for entrance, start in outer_doors.items():
        costs = dijkstra(start, children)
        for exit, end in outer_doors.items():
            if exit != entrance and end in costs:
                routes[entrance, exit] = costs[end]
    return routes


def dijkstra(start: Door, children: dict[XY, Routes]) -> dict[Door, Cost]:
    """Find the lowest cost from the start door to every reachable door."""
    costs: dict[Door, Cost] = {start: 0}
    queue: list[tuple[Cost, Door]] = [(0, start)]

    while queue:
        cost, door = heapq.heappop(queue)
        if cost > costs[door]:
            continue  # A cheaper way was found already.

        for next_door, step_cost in next_doors(door, children):
            new_cost = cost + step_cost
            if next_door not in costs or new_cost < costs[next_door]:
                costs[next_door] = new_cost
                heapq.heappush(queue, (new_cost, next_door))

    return costs


def next_doors(door: Door, children: dict[XY, Routes]) -> list[tuple[Door, Cost]]:
    position, side = door
    result: list[tuple[Door, Cost]] = []

    # Walk through the child to one of its other doors.
    routes = children[position]
    for other_side in HEADINGS:
        if (side, other_side) in routes:
            result.append(((position, other_side), routes[side, other_side]))

    # Step through the doorway into the neighbouring child, if there is
    # one. We arrive at the opposite door of that child.
    x, y = position
    dx, dy = DIRECTIONS[side]
    neighbour = (x + dx, y + dy)
    if neighbour in children:
        result.append(((neighbour, OPPOSITE[side]), 1))

    return result


if __name__ == "__main__":
    main()
