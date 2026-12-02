#!/usr/bin/env python3

import sys
from typing import Iterator, Literal
from itertools import cycle

Waypoint = str
Distance = int
Program = list[str] | str
Route = list[Waypoint]

WAYPOINTS: Route = ["r", "o", "y", "g", "b", "v"]


def main():
    program = read_program()
    distance = run_program(program)
    print(distance)


def read_program() -> Program:
    return list(input().strip())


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
    

if __name__ == "__main__":
    main()

