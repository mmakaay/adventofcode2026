#!/usr/bin/env python3

import sys
from dataclasses import dataclass
from collections.abc import Iterable
from heapq import heappush, heappop
from functools import reduce
from operator import mul

X = Y = int
Coordinate = tuple[X, Y]
Step = Robot = Shelter = Coordinate
Paths = set[Step]
Shelters = set[Shelter]
Robots = set[Robot]
Route = list[Step]


@dataclass
class Region:
    paths: Paths
    shelters: Shelters
    robots: Robots


def main():
    region = read_region()
    value = compute_signal_interference(region)

    print(value)


def read_region() -> Region:
    return parse_region(sys.stdin)


def parse_region(lines: Iterable[str]) -> Region:
    paths: Paths = set()
    shelters: Shelters = set()
    robots: Robots = set()

    for y, row in enumerate(lines):
        for x, char in enumerate(row):
            match char:
                case "@":
                    robots.add((x, y))
                    paths.add((x, y))
                case ".":
                    paths.add((x, y))
                case "S":
                    shelters.add((x, y))

    return Region(
        paths=paths,
        shelters=shelters,
        robots=robots,
    )


def compute_signal_interference(region: Region):
    nr_per_region: dict[int, int] = {}
    for (rx, ry) in region.robots: 
        path = find_path_to_safety(region, (rx, ry))
        nr_of_instructions = len(path) - 1
        nr_per_region[ry] = nr_per_region.get(ry, 0) + nr_of_instructions

    return reduce(mul, nr_per_region.values())


DIRECTIONS = (
    (1, 0), # right
    (-1, 0), # left
    (0, 1), # down
    (0, -1), # up
)


def find_path_to_safety(region: Region, robot: Robot):
    x, y = robot

    # All robots are in their own rectangular maze, and all shelters
    # are to the bottom right of them. Therefore we can keep this
    # simple and find the closest shelter down-right from the robot.
    candidates = ((sx, sy) for sx, sy in region.shelters if sx >= x and sy >= y)
    shelter = min(candidates, key=lambda s: (s[1], s[0]))

    # Find the path from the robot (x, y) to the shelter (sx, sy) position,
    # following only the neighbouring path steps.
    return find_path(region.paths, robot, shelter)


def manhattan_distance(a: Coordinate, b: Coordinate) -> int:
    (ax, ay), (bx, by) = a, b
    return abs(ax - bx) + abs(ay - by)


def find_path(paths: Paths, robot: Robot, shelter: Shelter) -> Route:
    """
    Returns the steps from robot to shelter (both inclusive).
    """
    queue: list[tuple[int, int, Step]] = [(manhattan_distance(robot, shelter), 0, robot)]
    came_from: dict[Step, Step] = {}
    costs: dict[Step, int] = {robot: 0}

    while queue:
        _, cost, step = heappop(queue)

        if step == shelter:
            path = [step]
            while step in came_from:
                step = came_from[step]
                path.append(step)
            return path[::-1]

        # Skip stale entries for steps we already reached more cheaply.
        if cost > costs[step]:
            continue

        x, y = step
        for dx, dy in DIRECTIONS:
            neighbour = (x + dx, y + dy)
            if neighbour not in paths and neighbour != shelter:
                continue

            new_cost = cost + 1
            if new_cost < costs.get(neighbour, new_cost + 1):
                costs[neighbour] = new_cost
                came_from[neighbour] = step
                heappush(queue, (new_cost + manhattan_distance(neighbour, shelter), new_cost, neighbour))

    # Should not happen, this is Advent of Code.
    raise ValueError("No solution possible")



if __name__ == "__main__":
    main()
