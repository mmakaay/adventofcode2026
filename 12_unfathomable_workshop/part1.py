#!/usr/bin/env python3

from typing import Callable, Hashable, Iterable, Literal, TypeVar
from dataclasses import dataclass
import heapq
import sys

X = Y = int
XY = tuple[X, Y]
Name = str
RecursiveMap = list[str]
MundaneMap = set[XY]
Cost = int
Heading = Literal["N", "E", "S", "W"]
# A door on the given side of a cell (mundane room) or child room
# (recursive room) at the given position.
Door = tuple[XY, Heading]
Routes = dict[frozenset[Heading], Cost]

# Typing for making the Dijkstra path finding generic for any
# type of node (in this case: mundane grid cell or recursive room cell).
Node = TypeVar("Node", bound=Hashable)
NeighboursProvider = Callable[[Node], Iterable[tuple[Node, Cost]]]


@dataclass(frozen=True)
class Room:
    """
    A room type as defined in the schematic.
    """
    name: Name
    size: int  # The recursive and mundane maps have the same size.
    recursive: RecursiveMap
    mundane: MundaneMap

Rooms = dict[Name, Room]

# The routes of every room type, at a single recursion level.
RoutesPerRoom = dict[Name, Routes]

Move = tuple[X, Y]

DIRECTIONS: dict[Heading, Move] = {
    "N": (0, -1),
    "E": (1, 0),
    "S": (0, 1),
    "W": (-1, 0),
}

OPPOSITE: dict[Heading, Heading] = {"N": "S", "E": "W", "S": "N", "W": "E"}

EXPANSIONS = 8  # Madness


def main():
    # Prepare the room definitions.
    rooms = read_rooms()

    # Initialize level 0: the routes through the mundane rooms.
    #
    # I only perform this route finding at level 0. What I checked
    # using the `part1_check_door_positions.py` script, is my hunch that
    # the only connections between rooms and recursive rooms are to the
    # middle of the N, E, S and W sides. After the first mundane resolving
    # of routes, we don't actually expand mundane maps to perform route
    # finding on those, but instead we "compress" each room to its possible
    # routes between theirs doors and the related costs for these routes.
    #
    # For recursive levels after this initialization, we find the shortest
    # routes by only looking at the compressed room traversal information,
    # forgetting all about what the mundane map would look like.
    routes: RoutesPerRoom = {
        name: find_best_routes_through_mundane_room(room)
        for name, room in rooms.items()
    }

    # This bit me hard... A total of 9 recursions is required. The start map
    # is level 1 (T's recursive grid, filled with mundane rooms). Every
    # expansion adds one level to that. Each level is built from the
    # routes of the level bofore it. Great fun when doing only 8 expansions
    # in total. The example input will never result in success
    # *bangs head on desk*.
    for _ in range(1 + EXPANSIONS):
        routes = {
            name: find_best_routes_through_recursive_room(room, routes)
            for name, room in rooms.items()
        }

    west_to_east: frozenset[Heading] = frozenset({"W", "E"})
    print(routes["T"][west_to_east] == 19472200)


def read_rooms() -> Rooms:
    """
    Load the room definitions from the input data.
    """
    sections = iter(sys.stdin.read().split("\n\n"))
    rooms: Rooms = {}
    while True:
        try:
            # Fetch room name.
            name = next(sections).split('"')[1]
    
            # Fetch recursive map.
            recursive = next(sections).split("\n")
    
            # Fetch mundane map.
            mundane: set[XY] = set()
            for y, row in enumerate(next(sections).split("\n")):
                for x, c in enumerate(row):
                    if c == ".":
                        mundane.add((x, y))
    
            rooms[name] = Room(
                name=name,
                size=len(recursive),
                recursive=recursive,
                mundane=mundane,
            )
        except StopIteration:
            break

    return rooms


def find_best_routes_through_mundane_room(room: Room) -> Routes:
    """
    Compute the minimum costs for traversing through a mundane room,
    between each of its doors.
    """

    def get_neighbours(cell: XY) -> Iterable[tuple[XY, Cost]]:
        """
        Returns the availabe neighbours for the requested cell coordinates
        in the mundane map.
        """
        x, y = cell
        for dx, dy in DIRECTIONS.values():
            neighbour = (x + dx, y + dy)
            if neighbour in room.mundane:
                yield neighbour, 1  # All steps weigh the same.

    return find_best_routes(door_positions(room.size), get_neighbours)


def find_best_routes_through_recursive_room(
    room: Room,
    previous_level_routes: RoutesPerRoom,
) -> Routes:
    """
    Compute the minimum costs for traversing through a recursive room,
    between each of its outer doors, given the routes of all room types
    one level down.

    Because every level can only have a single door in the middle of each
    side, a child room is fully described by its routes, and we never need
    to look inside it again.

    The nodes are the doors of all the child rooms. From a door you can:
    - move to another door of that child, at the cost we found before;
    - move to another room, which costs 1 step.
    """
    # Lay out the routes for the previous recursion level in a grid,
    # based on the recursive definition from the room definition.
    children: dict[XY, Routes] = {
        (x, y): previous_level_routes[name]
        for y, row in enumerate(room.recursive)
        for x, name in enumerate(row)
    }

    def get_neighbours(door: Door, children: dict[XY, Routes]) -> list[tuple[Door, Cost]]:
        position, side = door
        result: list[tuple[Door, Cost]] = []
    
        # Walk through the child room to one of its other doors.
        routes = children[position]
        for other_side in DIRECTIONS:
            route: frozenset[Heading] = frozenset({side, other_side})
            if other_side != side and route in routes:
                result.append(((position, other_side), routes[route]))
    
        # Step through the doorway into the neighbouring child, if there
        # is one. We arrive at the opposite door of that child.
        x, y = position
        dx, dy = DIRECTIONS[side]
        neighbour = (x + dx, y + dy)
        if neighbour in children:
            result.append(((neighbour, OPPOSITE[side]), 1))
    
        return result

    outer_doors: dict[Heading, Door] = {
        side: (position, side)
        for side, position in door_positions(room.size).items()
    }
    return find_best_routes(outer_doors, lambda door: get_neighbours(door, children))


def door_positions(size: int) -> dict[Heading, XY]:
    """
    The location of the doors. At any level, these are located in
    the middle of each side, so we can derive them from the grid size.

    In a mundane map these are cells. In a recursive map these are
    the child rooms that hold the outer doors: e.g. the N door is the
    N door of the top middle child.
    """
    center = size // 2
    return {
        "N": (center, 0),
        "E": (size - 1, center),
        "S": (center, size - 1),
        "W": (0, center),
    }


def find_best_routes(
    doors: dict[Heading, Node],
    get_neightbours: NeighboursProvider[Node],
) -> Routes:
    """
    Compute the minimum costs between each pair of doors, in a graph
    described by the neighbours function.
    """
    routes: Routes = {}

    # Trace best routes from any door to each other reachable door.
    for side, door in doors.items():
        # Find costs from the starting door to anything reachable.
        costs = dijkstra(door, get_neightbours)

        # Register the found costs.
        for other_side, other_door in doors.items():
            if side != other_side and other_door in costs:
                side_to_side: frozenset[Heading] = frozenset({side, other_side})
                routes[side_to_side] = costs[other_door]

    return routes


def dijkstra(start: Node, get_neightbours: NeighboursProvider[Node]) -> dict[Node, Cost]:
    """
    Find the lowest cost from the start node to every reachable node.

    When every step costs 1 (as in a mundane room), this visits the
    nodes in the same order as a BFS would. By using this property,
    I did not need an extra BFS function for finding the best routes
    in the mundane maps. Not sure if it got any cleaner by doing this,
    given the need for a more generic node typing setup.
    """
    costs: dict[Node, Cost] = {start: 0}
    queue: list[tuple[Cost, Node]] = [(0, start)]

    while queue:
        cost, node = heapq.heappop(queue)
        if cost > costs[node]:
            continue  # A cheaper way was found already.

        for next_node, step_cost in get_neightbours(node):
            new_cost = cost + step_cost
            if next_node not in costs or new_cost < costs[next_node]:
                costs[next_node] = new_cost
                heapq.heappush(queue, (new_cost, next_node))

    return costs


if __name__ == "__main__":
    main()
