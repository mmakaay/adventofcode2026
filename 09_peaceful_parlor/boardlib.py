from collections import deque
from collections.abc import Container, Iterable
from typing import Literal

X = Y = int
Position = tuple[X, Y]
Shape = int
# Maps every position on the board to its candidate trace shapes.
Board = dict[Position, set[Shape]]
Edge = tuple[Position, Position]
PrintTime = int

U = 0b1000 # Up
D = 0b0100 # Down
L = 0b0010 # Left
R = 0b0001 # Right
N = 0b0000 # No connection options

PROPAGATION_DIRECTIONS = (
    # x  y conn opposite conn
    (-1, 0, L, R),
    ( 1, 0, R, L),
    ( 0,-1, U, D),
    ( 0, 1, D, U),
)

TRACE_SHAPES: tuple[Shape, ...] = (
    U | D, # ┃
    L | R, # ━
    D | R, # ┏
    D | L, # ┓
    U | R, # ┗
    U | L, # ┛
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
    board: Board = {}
    for y, row in enumerate(map(str.strip, lines)):
        for x, cell in enumerate(row):
            if cell == ".":
                board[(x, y)] = set(TRACE_SHAPES)
            else:
                board[(x, y)] = {PARSE_MAP[cell]}

    return board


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
    x, y = pos

    def shape_fits(shape: Shape) -> bool:
        for dx, dy, conn, opposite in PROPAGATION_DIRECTIONS:
            neighbour = (x + dx, y + dy)
            # If the neighbour falls outside the board ...
            if neighbour not in board:
                # ... then reject the shape if it points to that neighbour.
                # Other shapes are ok.
                if shape & conn:
                    return False
            # If the neighbour is on the board then reject the shape if the
            # neighbour has no shape candidates that can connect to this shape.
            elif not any(
                bool(shape & conn) == bool(n & opposite)
                for n in board[neighbour]
            ):
                return False
        return True

    return {shape for shape in board[pos] if shape_fits(shape)}


def propagate_connections(board: Board) -> bool:
    """
    Eliminates options until nothing changes. Only the neighbours of a
    cell whose options shrank are re-examined.

    The board is modified in-place.
    Returns False if a contradiction was found.
    """
    queue = deque(board.keys())
    queued = set(queue)

    while queue:
        pos = queue.popleft()
        queued.discard(pos)

        valid = supported_options(board, pos)
        if valid == board[pos]:
            continue
        if not valid:
            return False
        board[pos] = valid

        x, y = pos
        for dx, dy, _, _ in PROPAGATION_DIRECTIONS:
            neighbour = (x + dx, y + dy)
            if neighbour in board and neighbour not in queued:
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
    print_time: PrintTime = 0

    for (x, y), options in board.items():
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
    if not board:
        return []
    width = max(x for x, _ in board) + 1
    height = max(y for _, y in board) + 1

    lines: list[str] = []
    for y in range(height):
        line = ["∙"] * width
        for x in range(width):
            shape = decided_shape(board[(x, y)])
            if shape is not None:
                line[x] = DISPLAY_MAP[shape]
        lines.append("".join(line))

    return lines
