#!/usr/bin/env python3

import sys
from collections.abc import Iterable
from itertools import permutations

Coordinate = tuple[int, int]
Trees = set[Coordinate]


def main():
    trees = read_map()
    number_of_squares = count_squares(trees)

    print(number_of_squares)


def read_map() -> Trees:
    return parse_map(sys.stdin)


def parse_map(forest_map: Iterable[str]) -> Trees:
    return {
        (x, y)
        for y, row in enumerate(map(str.strip, forest_map))
        for x, spot in enumerate(row)
        if spot == '#'
    }


def count_squares(trees: Trees) -> int:
    total = 0

    for (x1, y1), (x2, y2) in permutations(trees, 2):

        # To prevent duplicate counting, we only evaluate p1 when it is
        # the actual top-left corner of a possible square.
        if y2 < y1 or x2 <= x1:
            continue

        # Compute the vector elements between the two points.
        dx = x2 - x1
        dy = y2 - y1

        # For points p1 and p2, we now have to check if p3 and p4
        # exist within a square layout. Given this situation:
        #
        #        dx
        #       ___
        #      |   |
        #      p1
        #  . . # . .    --, dy
        #  . . . . # p2 --'
        # p4 # . . .
        #  . . . # .
        #       p3
        #
        # The points to start from are: p1 = (2, 0), p2 = (4, 1)
        # The vector components are: dx = 2, dy = 1
        # Using these, we can derive p3 and p4 from resp. p2 and p1.
        (x3, y3) = (x2 - dy, y2 + dx)
        (x4, y4) = (x1 - dy, y1 + dx)

        # If both p3 and p4 contain a tree, we found a square.
        if (x3, y3) in trees and (x4, y4) in trees:
            total += 1

    return total


if __name__ == "__main__":
    main()

