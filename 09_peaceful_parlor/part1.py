#!/usr/bin/env python3

import sys
from boardlib import *
from typing import Literal
from collections.abc import Iterable
from itertools import product


def main():
    board = read_board()
    while propagate_connections(board):
        pass

    display_board(board)
    print_time = compute_print_time(board)
    print(print_time, "µs")


def read_board() -> Board:
    return parse_board(sys.stdin)


def propagate_connections(board: Board) -> bool:
    """
    Propagate unambiguous connections.
    The board is updated in-place.
    Returns True when the board was updated.
    """
    w, h, elements = board
    reverse_map = { b: c for c, b in PARSE_MAP.items() if c not in "#." }
    updated = False 
    for x, y in product(range(w), range(h)):
        # Skip the cells that already have an element assigned.
        if (x, y) in elements:
            continue

        # Build connection options.
        implicit_conn = N  # includes open neightbour as possible connection
        explicit_conn = N  # includes only already set neighbours

        # Check what connection options are available.        
        for dx, dy, conn, opposite in  PROPAGATION_DIRECTIONS:
            # Get the neighbour position in the currentdirection.
            nx, ny = x + dx, y + dy
            if not (0 <= nx < w and 0 <= ny < h):
                continue

            # Fetch the neighbour cell.
            neighbour = elements.get((nx, ny))

            # And check if the neighbour allows for adding a new
            # direction to our connection options.
            if neighbour is None:
                implicit_conn |= conn
            elif neighbour & opposite:
                implicit_conn |= conn
                explicit_conn |= conn

        # Given the connection options found, see if we have an element
        # that would fit in the cell. If yes, place it in there.
        if explicit_conn in reverse_map:
            elements[(x, y)] = explicit_conn
            updated = True
        elif implicit_conn in reverse_map:
            elements[(x, y)] = implicit_conn
            updated = True

    return updated


if __name__ == "__main__":
    main()
