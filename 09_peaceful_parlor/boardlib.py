from collections import deque
from collections.abc import Container, Iterable
from itertools import product
from typing import Literal

Width = Height = X = Y = int
Position = tuple[X, Y]
Element = int
Shape = int
Elements = dict[Position, Shape]
Board = tuple[Width, Height, Elements]
Candidates = dict[Position, set[Shape]]
Edge = tuple[Position, Position]
PrintTime = int

U = 0b1000 # Up
D = 0b0100 # Down
L = 0b0010 # Left
R = 0b0001 # Right
N = 0b0000 # No connection options
A = 0b1111 # Any (in case of an empty cell)

TRACE_SHAPES: tuple[Shape, ...] = (
    U | D, # ┃
    L | R, # ━
    D | R, # ┏
    D | L, # ┓
    U | R, # ┗
    U | L, # ┛
)

PROPAGATION_DIRECTIONS = (
    # x  y conn opposite conn
    (-1, 0, L, R),
    ( 1, 0, R, L),
    ( 0,-1, U, D),
    ( 0, 1, D, U),
)

PARSE_MAP: dict[str, Shape] = {
    "#": N,
    "|": U | D,
    "-": L | R,
    "F": D | R,
    "7": D | L,
    "L": U | R,
    "J": U | L,
}

def parse_board(lines: Iterable[str]) -> Board:
    height: Height = 0
    width: Width = 0
    elements: Elements = {}
    for y, row in enumerate(map(str.strip, lines)):
        height += 1
        width = 0
        for x, cell in enumerate(row):
            width += 1
            if cell != ".":
                elements[(x, y)] = PARSE_MAP[cell]

    return (width, height, elements)


def build_candidates(board: Board) -> Candidates:
    """
    Builds a dict, mapping each grid position to its candidate trace shapes.
    When the shape is already known for a cell, then store only that shape.
    """
    w, h, e = board
    return {
        (x, y): {e[(x, y)]} if (x, y) in e else set(TRACE_SHAPES)
        for x, y in product(range(w), range(h))
    }


def supported_options(board: Board, candidates: Candidates, pos: Position) -> set[Shape]:
    """
    Returns the options for a cell that are compatible with at least one
    candidate option of each neighbour (and don't leave the board).
    """
    w, h, _ = board
    x, y = pos

    def shape_fits(shape: Shape) -> bool:
        for dx, dy, conn, opposite in PROPAGATION_DIRECTIONS:
            nx, ny = x + dx, y + dy
            # If the neighbour falls outside the board ...
            if not (0 <= nx < w and 0 <= ny < h):
                # ... then reject the shape if it points to that neighbour.
                # Other shapes are ok.
                if shape & conn:
                    return False
            # If the neighbour is on the board then reject the shape if the
            # neighbour has no shape candidates that can connect to this shape.
            elif not any(
                bool(shape & conn) == bool(n & opposite)
                for n in candidates[(nx, ny)]
            ):
                return False
        return True

    return {shape for shape in candidates[pos] if shape_fits(shape)}


def propagate_connections(board: Board, candidates: Candidates) -> bool:
    """
    Eliminates options until nothing changes. Only the neighbours of a
    cell whose options shrank are re-examined.

    The candidates data are modified in-place.
    Returns False if a contradiction was found.
    """
    w, h, _ = board
    queue = deque(candidates.keys())
    queued = set(queue)

    while queue:
        pos = queue.popleft()
        queued.discard(pos)

        valid = supported_options(board, candidates, pos)
        if valid == candidates[pos]:
            continue
        if not valid:
            return False
        candidates[pos] = valid

        x, y = pos
        for dx, dy, _, _ in PROPAGATION_DIRECTIONS:
            neighbour = (x + dx, y + dy)
            nx, ny = neighbour
            if 0 <= nx < w and 0 <= ny < h and neighbour not in queued:
                queue.append(neighbour)
                queued.add(neighbour)

    return True


PRINT_TIME: dict[Shape, PrintTime] = {
    U | D: 2,   # ┃
    L | R: 3,   # ━
    D | R: 5,   # ┏
    D | L: 7,   # ┓
    U | R: 11,  # ┗
    U | L: 13,  # ┛
}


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


DISPLAY_MAP: dict[int, str] = {
    N: "░",
    U | D: "┃",
    L | R: "━",
    D | R: "┏",
    D | L: "┓",
    U | R: "┗",
    U | L: "┛",
}


def display_board(board: Board):
    for line in format_board(board):
        print(line)


def format_board(board: Board) -> list[str]:
    w, h, elements = board

    lines: list[str] = []
    for y in range(h):
        line = ["∙"] * w
        for x in range(w):
            pos = (x, y)
            if pos in elements:
                line[x] = DISPLAY_MAP.get(elements[pos], chr(elements[pos]))
        lines.append("".join(line))

    return lines
