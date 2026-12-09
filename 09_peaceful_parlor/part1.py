#!/usr/bin/env python3

import sys
from typing import Literal
from collections.abc import Iterable
from itertools import product

Width = int
Height = int
X = Y = int
Position = tuple[X, Y]
Element = Literal["F", "J", "L", "7", "|", "-", "#", "."]
Elements = dict[Position, Element]
Connections = int
Board = tuple[Width, Height, Elements]
PrintTime = int

U = 0b1000 # Up
D = 0b0100 # Down
L = 0b0010 # Left
R = 0b0001 # Right
N = 0b0000 # No connection options
A = 0b1111 # Any (in case of an empty cell)

GATE_MAP: dict[Element, Connections] = {
    ".": A,
    "#": N,
    "|": U | D,
    "-": L | R,
    "F": D | R,
    "7": D | L,
    "L": U | R,
    "J": U | L,
}

PRINT_TIME: dict[Connections, PrintTime] = {
    U | D: 2,   # ┃
    L | R: 3,   # ━
    D | R: 5,   # ┏
    D | L: 7,   # ┓
    U | R: 11,  # ┗
    U | L: 13,  # ┛
}

DISPLAY_MAP: dict[int, str] = {
    A: "∙",
    N: "░",
    U | D: "┃",
    L | R: "━",
    D | R: "┏",
    D | L: "┓", 
    U | R: "┗",
    U | L: "┛",
}


def main():
    board = read_board()
    while propagate_connections(board):
        pass
    print_time = compute_print_time(board)

    print(print_time, "µs")


def read_board() -> Board:
    return parse_board(sys.stdin)


def parse_board(lines: Iterable[str]) -> Board:
    height: Height = 0
    elements: Elements = {}
    for y, row in enumerate(map(str.strip, lines)):
        height += 1
        width: Width = 0
        for x, cell in enumerate(row):
            width += 1
            if cell != ".":
                elements[(x, y)] = GATE_MAP[cell]

    return (width, height, elements)


def propagate_connections(board: Board) -> bool:
    """
    Propagate unambiguous connections.
    The board is updated in-place.
    Returns True when the board was updated.
    """
    w, h, elements = board
    reverse_map = { b: c for c, b in GATE_MAP.items() if c not in "#." }
    updated = False 
    for x, y in product(range(w), range(h)):
        # Skip the cells that already have an element assigned.
        if (x, y) in elements:
            continue

        # Build connection options.
        implicit_conn = N  # includes open neightbour as possible connection
        explicit_conn = N  # includes only already set neighbours

        # Check what connection options are available.        
        directions = [
            (-1,  0, L, R),  # left
            ( 1,  0, R, L),  # right
            ( 0, -1, U, D),  # up
            ( 0,  1, D, U),  # down
        ]
        for dx, dy, conn, opposite in  directions:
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


def compute_print_time(board: Board) -> PrintTime:
    w, h, elements = board
    print_time: PrintTime = 0

    for (x, y), element in elements.items():
        if element in PRINT_TIME:
            base_print_time = PRINT_TIME[element]
            position_factor = 1 + y + x * 1_000
            time_for_element = base_print_time * position_factor
            print_time += time_for_element

    return print_time


def display_board(board: Board):
    for line in format_board(board):
        print(line)


def format_board(board: Board) -> list[str]:
    w, h, elements = board

    lines: list[str] = []
    for y in range(h):
        line = [DISPLAY_MAP[0b1111]] * w
        for x in range(w):
            pos = (x, y)
            if pos in elements:
                line[x] = DISPLAY_MAP[elements[pos]]
        lines.append("".join(line))

    return lines


if __name__ == "__main__":
    main()
