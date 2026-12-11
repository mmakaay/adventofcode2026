from collections import deque
from collections.abc import Container, Iterable
from typing import Literal

Width = Height = X = Y = int
Position = tuple[X, Y]
Shape = int
Candidates = dict[Position, set[Shape]]
Board = tuple[Width, Height, Candidates]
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
    """
    Builds the board, mapping each grid position to its candidate trace
    shapes. When the shape is already known for a cell, then only that
    shape is stored. An empty cell can still hold any trace shape.
    """
    height: Height = 0
    width: Width = 0
    candidates: Candidates = {}
    for y, row in enumerate(map(str.strip, lines)):
        height += 1
        width = 0
        for x, cell in enumerate(row):
            width += 1
            if cell == ".":
                candidates[(x, y)] = set(TRACE_SHAPES)
            else:
                candidates[(x, y)] = {PARSE_MAP[cell]}

    return (width, height, candidates)


def decided_shape(options: set[Shape]) -> Shape | None:
    """
    Returns the shape for a cell when only one option is left, None otherwise.
    """
    return next(iter(options)) if len(options) == 1 else None


def supported_options(board: Board, pos: Position) -> set[Shape]:
    """
    Returns the options for a cell that are compatible with at least one
    candidate option of each neighbour (and don't leave the board).
    """
    w, h, candidates = board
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


def propagate_connections(board: Board) -> bool:
    """
    Eliminates options until nothing changes. Only the neighbours of a
    cell whose options shrank are re-examined.

    The board's candidates are modified in-place.
    Returns False if a contradiction was found.
    """
    w, h, candidates = board
    queue = deque(candidates.keys())
    queued = set(queue)

    while queue:
        pos = queue.popleft()
        queued.discard(pos)

        valid = supported_options(board, pos)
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
    _, _, candidates = board
    print_time: PrintTime = 0

    for (x, y), options in candidates.items():
        shape = decided_shape(options)
        if shape in PRINT_TIME:
            base_print_time = PRINT_TIME[shape]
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
    """
    Formats the board, showing undecided cells as "∙".
    """
    w, h, candidates = board

    lines: list[str] = []
    for y in range(h):
        line = ["∙"] * w
        for x in range(w):
            shape = decided_shape(candidates[(x, y)])
            if shape is not None:
                line[x] = DISPLAY_MAP[shape]
        lines.append("".join(line))

    return lines
