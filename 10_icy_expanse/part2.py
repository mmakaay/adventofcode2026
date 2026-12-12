#!/usr/bin/env python3

import sys
from dataclasses import dataclass, field
from collections.abc import Iterable
from heapq import heappush, heappop
from functools import reduce
from operator import mul

X = Y = int
Coordinate = tuple[X, Y]
Step = Robot = Shelter = Coordinate
Paths = set[Step]
Shelters = tuple[Shelter, ...]
Robots = tuple[Robot, ...]
Direction = Coordinate
Instructions = list[Direction]
Distance = float
Cost = int

@dataclass
class Region:
    paths: Paths = field(default_factory=set)
    shelters: Shelters = field(default_factory=tuple)
    robots: Robots = field(default_factory=tuple)

Regions = list[Region]

DIRECTIONS: dict[Direction, str] = {
    (-1, 0): "L",
    (0, -1): "U",
    (1, 0): "R",
    (0, 1): "D",
}


def main():
    regions = read_regions()

    interference = 1
    for region in regions:
        path = find_instructions_for_region(region)
        print("".join(DIRECTIONS[s] for s in path), len(path))
        interference *= len(path)

    print("Interference:", interference)


def read_regions() -> Regions:
    return parse_regions(sys.stdin)


def parse_regions(lines: Iterable[str]) -> Regions:
    regions: Regions = []

    joined_lines = "\n".join(l.strip() for l in lines).strip()
    region_lines = (l.split() for l in joined_lines.split("\n\n"))

    for lines in region_lines:
        region = Region()
        regions.append(region)

        for y, row in enumerate(lines):
            for x, char in enumerate(row):
                match char:
                    case "@":
                        region.robots = tuple(sorted((*region.robots, (x, y))))
                        region.paths.add((x, y))
                    case "S":
                        region.shelters = tuple(sorted((*region.shelters, (x, y))))
                        region.paths.add((x, y))
                    case ".":
                        region.paths.add((x, y))

    return regions


def find_instructions_for_region(region: Region) -> Instructions:
    """
    Find the shortest path using broadcast mode that brings all the
    robots to their shelter.
    """

    # All robots are in their own rectangular maze, and all shelters
    # are to the bottom right of them. Therefore, the sorted robots
    # and shelters from the Region already map each robot to its
    # own shelter.

    # True maze distance from every field to each robot's own shelter.
    distances = [shelter_distances(region.paths, shelter) for shelter in region.shelters]

    def distance(robots: Robots) -> int:
        # The robot furthest from its shelter is a lower bound on the instructions left.
        return max(d[robot] for d, robot in zip(distances, robots))

    queue: list[tuple[Distance, Cost, Robots]] = [(distance(region.robots), 0, region.robots)]
    came_from: dict[Robots, Robots] = {}
    from_direction: dict[Robots, Direction] = {}
    costs: dict[Robots, int] = {region.robots: 0}

    while queue:
        _, cost, robots = heappop(queue)

        if robots == region.shelters:
            instructions = []
            while robots in came_from:
                instructions.append(from_direction[robots])
                robots = came_from[robots]
            return instructions[::-1]

        # Skip stale entries for steps we already reached more cheaply.
        if cost > costs[robots]:
            continue

        for dx, dy in DIRECTIONS:
            neighbours: list[Robot] = []
            at_least_one_moved = False
            for x, y in robots:
                nx = x + dx
                ny = y + dy
                if (nx, ny) in region.paths:
                    at_least_one_moved = True
                    neighbours.append((nx, ny))
                else:
                    neighbours.append((x, y))

            if not at_least_one_moved:
                continue

            new_cost = cost + 1
            new_robots = tuple(neighbours)
            if new_cost < costs.get(new_robots, new_cost + 1):
                costs[new_robots] = new_cost
                came_from[new_robots] = robots
                from_direction[new_robots] = (dx,dy)
                heappush(queue, (new_cost + distance(new_robots), new_cost, new_robots))

    # Should not happen, this is Advent of Code.
    raise ValueError("No solution possible")


def shelter_distances(paths: Paths, shelter: Shelter) -> dict[Step, int]:
    """Breadth-first search from the shelter: the walking distance of every reachable field."""
    distances = {shelter: 0}
    queue = [shelter]
    while queue:
        next_queue = []
        for x, y in queue:
            for dx, dy in DIRECTIONS:
                neighbour = (x + dx, y + dy)
                if neighbour in paths and neighbour not in distances:
                    distances[neighbour] = distances[(x, y)] + 1
                    next_queue.append(neighbour)
        queue = next_queue
    return distances


if __name__ == "__main__":
    main()
