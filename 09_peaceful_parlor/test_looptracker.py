"""
Tests for LoopTracker, written to also explain how it works.

Every cell starts as its own little set. Each connection between two
cells (an "edge") joins their sets. Each set is a) tree: every cell
points to a parent, and the cell at the top (pointing to itself) is
the root that names the set.

Joining two cells that are already in the same set closes a loop.
That is only allowed once, and only when the loop holds every trace cell,
because the solution must be one single big loop.
"""

import pytest
from part2 import LoopTracker

# A 2x2 square: the smallest possible loop.
#
#   ┏┓    (0,0) ━ (1,0)
#   ┗┛      ┃       ┃
#         (0,1) ━ (1,1)
SQUARE = [(0, 0), (1, 0), (0, 1), (1, 1)]
SQUARE_EDGES = [
    ((0, 0), (1, 0)),  # top
    ((1, 0), (1, 1)),  # right
    ((1, 1), (0, 1)),  # bottom
    ((0, 1), (0, 0)),  # left: closes the loop
]

# A 4x2 board, holding two 2x2 squares side by side. Every cell has two
# connections, but the traces form two separate loops: not a solution.
#
#   ┏┓┏┓
#   ┗┛┗┛
TWO_SQUARES = [(x, y) for y in range(2) for x in range(4)]
LEFT_SQUARE_EDGES = SQUARE_EDGES
RIGHT_SQUARE_EDGES = [
    ((x + 2, y), (bx + 2, by)) for (x, y), (bx, by) in SQUARE_EDGES
]


@pytest.fixture
def square() -> LoopTracker:
    return LoopTracker(SQUARE)


# --------------------------------------------------------------------------
# Starting state
# --------------------------------------------------------------------------

def test_every_cell_starts_as_its_own_set(square):
    for cell in SQUARE:
        assert square.find(cell) == cell
        assert square.size[cell] == 1

    assert square.total == 4
    assert square.closed is False
    assert square.history == []


# --------------------------------------------------------------------------
# Joining sets
# --------------------------------------------------------------------------

def test_join_puts_two_cells_in_the_same_set(square):
    assert square.join((0, 0), (1, 0))

    assert square.find((0, 0)) == square.find((1, 0))
    assert square.size[square.find((0, 0))] == 2
    # Cells that were not involved are untouched.
    assert square.find((0, 1)) == (0, 1)


def test_join_connects_cells_through_chains():
    """
    Cells don't have to be joined directly to end up in the same set:
    a chain of joins links everything along a trace.
    """
    tracker = LoopTracker([(0, 0), (1, 0), (2, 0), (3, 0)])
    tracker.join((0, 0), (1, 0))
    tracker.join((2, 0), (3, 0))
    assert tracker.find((0, 0)) != tracker.find((3, 0))

    tracker.join((1, 0), (2, 0))
    assert tracker.find((0, 0)) == tracker.find((3, 0))
    assert tracker.size[tracker.find((0, 0))] == 4


def test_history_records_the_attached_root(square):
    """
    Every successful join records which root got a new parent. That is
    all undo() needs to reverse the join.
    """
    square.join((0, 0), (1, 0))
    attached = square.history[-1]

    assert attached in {(0, 0), (1, 0)}  # no real biggest chain, check both
    assert square.parent[attached] != attached


# --------------------------------------------------------------------------
# Closing loops
# --------------------------------------------------------------------------

def test_closing_the_loop_through_every_cell_is_allowed(square):
    for a, b in SQUARE_EDGES[:3]:
        assert square.join(a, b)
    assert square.closed is False

    # (0,1) and (0,0) are already connected through the other three
    # cells, so this join closes the loop. The loop holds all 4 cells.
    assert square.join(*SQUARE_EDGES[3])
    assert square.closed is True
    assert square.history[-1] is None


def test_closing_a_loop_that_misses_cells_is_rejected():
    """
    The left square closes while the right half of the board is still
    loose: that would leave a second, separate loop. Rejected.
    """
    tracker = LoopTracker(TWO_SQUARES)
    for a, b in LEFT_SQUARE_EDGES[:3]:
        assert tracker.join(a, b)

    assert not tracker.join(*LEFT_SQUARE_EDGES[3])
    assert tracker.closed is False
    # A rejected join changes nothing.
    assert len(tracker.history) == 3


def test_a_board_of_two_separate_loops_is_never_accepted():
    """
    Whatever the order, one of the two squares has to close first,
    and at that moment it does not hold every cell.
    """
    tracker = LoopTracker(TWO_SQUARES)
    results = [
        tracker.join(a, b)
        for a, b in LEFT_SQUARE_EDGES + RIGHT_SQUARE_EDGES
    ]

    assert results.count(False) == 2
    assert tracker.closed is False


def test_only_one_loop_can_be_closed(square):
    """
    After the big loop is closed, any extra connection would add a
    shortcut inside it, so it is rejected.
    """
    square.apply(SQUARE_EDGES)
    assert square.closed is True

    # A diagonal isn't a real trace connection, but it shows the rule:
    # both cells are already in the (closed) loop.
    assert not square.join((0, 0), (1, 1))


# --------------------------------------------------------------------------
# Undo, for backtracking
# --------------------------------------------------------------------------

def test_undo_reverses_joins_in_reverse_order(square):
    # Create 3 connected traces.
    square.join((0, 0), (1, 0))
    square.join((1, 0), (1, 1))

    # First undo must undo the second join from above.
    square.undo(1)
    assert square.find((0, 0)) == square.find((1, 0)) # first is still joined
    assert square.size[square.find((0, 0))] == 2
    assert square.find((1, 1)) == (1, 1) #  Second is disjoined

    # Second undo must undo the first join.
    square.undo(1)
    for cell in SQUARE:
        assert square.find(cell) == cell
        assert square.size[cell] == 1
    assert square.history == []


def test_undo_reopens_a_closed_loop(square):
    square.apply(SQUARE_EDGES)
    assert square.closed is True

    square.undo(1)
    assert square.closed is False
    # The cells are still connected in a line, the loop just isn't closed.
    assert len({square.find(cell) for cell in SQUARE}) == 1


def test_undo_restores_the_exact_previous_state(square):
    square.join((0, 0), (1, 0))
    before = (dict(square.parent), dict(square.size), square.closed)

    square.apply(SQUARE_EDGES[1:])
    square.undo(3)

    assert (square.parent, square.size, square.closed) == before


# --------------------------------------------------------------------------
# apply(): all edges or none
# --------------------------------------------------------------------------

def test_apply_joins_all_provided_edges(square):
    assert square.apply(SQUARE_EDGES)
    assert len(square.history) == len(SQUARE_EDGES)
    assert square.closed is True


def test_apply_is_all_or_nothing():
    """
    An option for a group adds several edges. If one of them would close
    a loop too early, the whole option is invalid, and the edges that
    were already joined are rolled back.
    """
    tracker = LoopTracker(TWO_SQUARES)
    tracker.apply(LEFT_SQUARE_EDGES[:2])
    before = (dict(tracker.parent), dict(tracker.size), list(tracker.history))

    # The first edge is fine, the second closes the left square early.
    edges = [LEFT_SQUARE_EDGES[2], LEFT_SQUARE_EDGES[3]]
    assert not tracker.apply(edges)

    assert (tracker.parent, tracker.size, tracker.history) == before


def test_trying_an_option_without_keeping_it(square):
    """
    The search checks whether an option still fits by applying it and
    immediately undoing it: see fitting() in choose_group_options().
    """
    edges = SQUARE_EDGES[:2]
    assert square.apply(edges)
    square.undo(len(edges))

    for cell in SQUARE:
        assert square.find(cell) == cell
