#!/usr/bin/env python3

import sys
from collections.abc import Iterable
from itertools import permutations

Coordinate = tuple[int, int]
Trees = set[Coordinate]


def main():
    forest = read_map()
    number_of_squares = count_squares(forest)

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

        # We only evaluate p1 when it is the top-left corner of a
        # possible square.
        if y2 != y1 or x2 <= x1:
            continue

        # Compute the vector elements between the two points.
        dx = x2 - x1
        dy = y2 - y1

        # And predict where p3 and p4 should be to form a full square.
        (x3, y3) = (x2 - dy, y2 + dx)
        (x4, y4) = (x1 - dy, y1 + dx)

        # If both p3 and p4 contain a tree, we found a square.
        if (x3, y3) in trees and (x4, y4) in trees:
            total += 1

    return total


if __name__ == "__main__":
    main()
