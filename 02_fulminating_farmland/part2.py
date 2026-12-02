#!/usr/bin/env python3
#
# This solution works, but during golfing I found a much simpler solution
# for finding the best possible route. I'll keep this solution as-is,
# since it is correct and operational, but if for the epic solution
# to the problem, check out golf2.py, and for the rationale behind that
# one, you can check my comments in golf2-v1.py.

import sys
from typing import Iterator, Literal
from functools import cache
from itertools import cycle
from collections import Counter

Waypoint = str
Distance = int
Program = list[str] | str
Route = list[str]

WAYPOINTS: Route = ["r", "o", "y", "g", "b", "v"]


def read_program() -> Program:
    return list(input().strip())


def optimize_program(program: Program) -> Program:
    # Strategy:
    # We know that going from the a waypoint to that same waypoint
    # is the longest route possible. Therefore we can limit our
    # problem space here by collapsing all waypoints from the
    # program into their counts. After this, we can solve the max
    # route using each waypoint in the program only once to know
    # in what order to visit the waypoints. Once we know that max
    # route, we can use the counter to expand that route back into
    # a full program.

    counts = Counter(program)

    def get_distance(a: Waypoint, b: Waypoint) -> Distance:
        n = len(WAYPOINTS)
        pos_a = WAYPOINTS.index(a)
        pos_b = WAYPOINTS.index(b)
        return (pos_b - pos_a) % n or n

    @cache
    def find_best(current: Waypoint, unvisited: set[Waypoint]) -> tuple[Distance, Route]:
        if not unvisited:
            return 0, []

        candidates = []
        for waypoint in unvisited:
            distance, route = find_best(waypoint, frozenset(unvisited - {waypoint}))
            candidates.append((
                get_distance(current, waypoint) + distance,
                [waypoint] + route,
            ))

        # Because we use the distance as the first tuple element, sorting will
        # automatically be done based on that field. The route is only secondary
        # in sorting.
        return max(candidates)

    _, best_order = find_best(WAYPOINTS[0], frozenset(counts))

    # Expand the best order back into a full program.
    optimized = [
        waypoint
        for waypoint in best_order
        for _ in range(counts[waypoint])
    ]

    return optimized


def run_program(program: Program) -> Distance:
    distance = 0
    waypoints = cycle(WAYPOINTS)
    next(waypoints)

    for next_stop in program:
        for next_step in waypoints:
            distance += 1
            if next_stop == next_step:
                break

    return distance


def main():
    program = read_program()
    optimized_program = optimize_program(program)
    distance = run_program(optimized_program)
    print(distance)
    

if __name__ == "__main__":
    main()
