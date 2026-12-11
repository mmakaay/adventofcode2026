#!/usr/bin/env python3

import sys

from boardlib import *


def main():
    board = read_board()
    if not propagate_connections(board):
        # Should not happen, it's Advent of Code.
        raise ValueError("Board cannot be resolved")

    display_board(board)
    print_time = compute_print_time(board)
    print(print_time, "µs")


def read_board() -> Board:
    return parse_board(sys.stdin)


if __name__ == "__main__":
    main()
