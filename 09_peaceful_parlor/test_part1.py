import pytest

from part1 import (
    TRACE_SHAPES,
    Board,
    compute_print_time,
    format_board,
    parse_board,
    propagate_connections,
)


@pytest.fixture
def board() -> Board:
    return parse_board(
        [
            "..........\n",
            ".|.F..|...\n",
            "..|....-..\n",
            "...L.F-..J\n",
            "L...#...-.\n",
            ".....-...|\n",
            "..7#L..|..\n",
            "|.........\n",
            "..||..-.-.\n",
            "..........\n",
        ]
    )


def test_parse_board(board):
    # Every cell of the 10x10 grid is on the board.
    assert set(board) == {(x, y) for x in range(10) for y in range(10)}

    # Cells from the input have their shape as the only candidate.
    known = {
        (1, 1): 12,
        (3, 1): 5,
        (6, 1): 12,
        (2, 2): 12,
        (7, 2): 3,
        (3, 3): 9,
        (5, 3): 5,
        (6, 3): 3,
        (9, 3): 10,
        (0, 4): 9,
        (4, 4): 0,
        (8, 4): 3,
        (5, 5): 3,
        (9, 5): 12,
        (2, 6): 6,
        (3, 6): 0,
        (4, 6): 9,
        (7, 6): 12,
        (0, 7): 12,
        (2, 8): 12,
        (3, 8): 12,
        (6, 8): 3,
        (8, 8): 3,
    }
    for pos, shape in known.items():
        assert board[pos] == {shape}

    # Empty cells can still hold any trace shape.
    for pos, options in board.items():
        if pos not in known:
            assert options == set(TRACE_SHAPES)


def test_format_board_shows_undecided_cells_as_dots(board):
    assert format_board(board) == [
        "∙∙∙∙∙∙∙∙∙∙",
        "∙┃∙┏∙∙┃∙∙∙",
        "∙∙┃∙∙∙∙━∙∙",
        "∙∙∙┗∙┏━∙∙┛",
        "┗∙∙∙░∙∙∙━∙",
        "∙∙∙∙∙━∙∙∙┃",
        "∙∙┓░┗∙∙┃∙∙",
        "┃∙∙∙∙∙∙∙∙∙",
        "∙∙┃┃∙∙━∙━∙",
        "∙∙∙∙∙∙∙∙∙∙",
    ]


def test_propagate_connections(board):
    assert propagate_connections(board)

    assert format_board(board) == [
        "┏┓┏━∙∙∙∙∙┓",
        "┃┃┃┏∙∙┃┗∙∙",
        "∙∙┃┃┏┛┗━∙∙",
        "∙∙∙┗┛┏━∙∙┛",
        "┗∙∙┓░┗∙∙━┓",
        "┏∙∙┛┏━∙┏┓┃",
        "┃┏┓░┗∙∙┃┃┃",
        "┃┃┃┏∙∙∙┛┗┛",
        "┃┃┃┃∙∙━━━┓",
        "┗┛┗┛┗━━━━┛",
    ]


def test_compute_print_time_for_tiny_example():
    board = parse_board(["F-7", "|#|", "L-J"])
    print_time = compute_print_time(board)
    assert print_time == 50104


def test_propagate_connections_detects_contradiction():
    # On a board of a single row, every trace shape points off the board:
    # ━ to the left or right, all other shapes up or down.
    board = parse_board([".."])
    assert not propagate_connections(board)


def test_compute_print_time(board):
    assert propagate_connections(board)
    print_time = compute_print_time(board)

    assert print_time == 1853455
