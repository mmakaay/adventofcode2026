import pytest
from part1 import (
    parse_board,
    display_board,
    format_board,
    propagate_connections,
    compute_print_time,
    Board,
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
    width, height, elements = board
    assert width == 10
    assert height == 10
    assert elements == {
        (1, 1): 12, (3, 1): 5, (6, 1): 12, (2, 2): 12,
        (7, 2): 3, (3, 3): 9, (5, 3): 5, (6, 3): 3,
        (9, 3): 10, (0, 4): 9, (4, 4): 0, (8, 4): 3,
        (5, 5): 3, (9, 5): 12, (2, 6): 6, (3, 6): 0,
        (4, 6): 9, (7, 6): 12, (0, 7): 12, (2, 8): 12,
        (3, 8): 12, (6, 8): 3, (8, 8): 3
    }
 

def test_propagate_connections(board):
    while propagate_connections(board):
        pass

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


def test_compute_print_time(board):
    while propagate_connections(board):
        pass
    print_time = compute_print_time(board)

    assert print_time == 1853455

