#!/usr/bin/env python3

import sys
from boardlib import *
from looptracker import LoopTracker
from collections import deque
from collections.abc import Container, Iterable
from itertools import product
from typing import Literal

Group = list[Position]
GroupOption = dict[Position, Shape]


def main():
    board = read_board()
    connect_all_traces(board)
    display_board(board)

    print_time = compute_print_time(board)
    print(print_time, "µs")


def read_board() -> Board:
    return parse_board(sys.stdin)


def connect_all_traces(board: Board) -> None:
    candidates = build_candidates(board)

    # Start with logic only, adding obvious unambiguous connections
    # by eliminating impossible trace shape candidates.
    if not propagate_connections(board, candidates):
        raise ValueError("Board cannot be resolved")

    # After applying logic, there might still be groups of empty cells left
    # for which multiple trace shapes would fit. These need some more work for
    # resolving. Start by finding all undecided side by side connected groups
    # of cells .
    groups = find_undecided_groups(candidates)

    # For each group of cells, generate a list of possible trace layouts.
    group_options = [
        enumerate_group_options(candidates, group)
        for group in groups
    ]

    # Create a LoopTracker that we can use to combine partial traces, and
    # to find if we found a full loop.
    all_trace_cells = [pos for pos, options in candidates.items() if options != {N}]
    tracker = LoopTracker(all_trace_cells)

    # Connect all edges that were already decided upon above in the tracker.
    for a, b in decided_edges(candidates):
        if not tracker.join(a, b):
            # Should not happen, it's Advent of Code.
            raise ValueError("Fixed traces already contain a closed loop")

    # Select the group options that combine into a full loop.
    fixes_for_groups = fix_connections(tracker, group_options)
    if fixes_for_groups is None:
        # Should not happen, it's Advent of Code.
        raise ValueError("Board cannot be resolved")

    # Update the board with the fixed traces.
    _, _, elements = board
    for pos, options in candidates.items():
        if len(options) == 1:
            elements[pos] = next(iter(options))
    for fixes in fixes_for_groups:
        for pos, shape in fixes.items():
            elements[pos] = shape


def find_undecided_groups(candidates: Candidates) -> list[Group]:
    """
    Returns groups of cells that still have more than one shape option.
    Cells are in the same group when they touch side by side (diagonal
    neighbours don't count).

    Within a group, every cell after the first is a neighbour of an
    earlier one. Filling in the cells in this order lets bad choices be
    rejected early, see enumerate_group_options().
    """
    undecided = {pos for pos, options in candidates.items() if len(options) > 1}
    groups: list[Group] = []

    while undecided:
        start = min(undecided)
        undecided.remove(start)
        group = [start]
        queue = deque([start])
        while queue:
            x, y = queue.popleft()
            for dx, dy, _, _ in PROPAGATION_DIRECTIONS:
                neighbour = (x + dx, y + dy)
                if neighbour in undecided:
                    undecided.remove(neighbour)
                    group.append(neighbour)
                    queue.append(neighbour)
        groups.append(group)

    return groups


def enumerate_group_options(candidates: Candidates, group: Group) -> list[GroupOption]:
    """
    Returns every way to fill the group with shapes that fit each other.
    Fit with the decided cells around the group is already guaranteed by
    the propagation step, so only pairs inside the group are checked.

    Each option also gets checked for small loops that are closed within
    the group itself, which can never be part of a valid solution, since
    we are looking for a single loop, connecting all traces.
    """
    options: list[GroupOption] = []
    assignment: GroupOption = {}

    def fits(pos: Position, shape: Shape) -> bool:
        """
        Check if the shape is compatible with all already assigned
        neighbours around the provided position.
        """
        x, y = pos
        for dx, dy, conn, opposite in PROPAGATION_DIRECTIONS:
            neighbour = (x + dx, y + dy)
            if neighbour in assignment:
                if bool(shape & conn) != bool(assignment[neighbour] & opposite):
                    return False
        return True

    def assign(index: int):
        # If all group cells have been assigned ...
        if index == len(group):
            # ... and they do not result in an internal loop ...
            if not has_closed_loop(assignment):
                # ... then this might be a feasible option.
                # Add it to the list as a copy, so all options get their own dict.
                options.append(dict(assignment))
            return

        # Traverse all possible shape options though the group cells.
        pos = group[index]
        for shape in candidates[pos]:
            if fits(pos, shape):
                assignment[pos] = shape
                assign(index + 1)
                del assignment[pos]

    assign(0)

    # Should not happen, it's Advent of Code.
    if not options:
        raise ValueError(f"Group at {group[0]} cannot be filled")

    return options


def has_closed_loop(cells: GroupOption) -> bool:
    """
    Returns True if some of the given cells form a loop inside the group.
    """
    tracker = LoopTracker(cells.keys())
    # LoopTracker returns False when joining result in an illegal loop.
    return any(not tracker.join(a, b) for a, b in edges_of(cells, cells))


def decided_edges(candidates: Candidates) -> list[Edge]:
    decided = {
        pos: next(iter(options))
        for pos, options in candidates.items()
        if len(options) == 1
    }
    return edges_of(decided, decided)


def edges_of(cells: GroupOption, assigned: Container[Position]) -> list[Edge]:
    """
    Returns the connections leaving the given cells that end in a cell
    from `assigned`. A connection between two of the given cells is listed once.
    """
    edges: list[Edge] = []
    for (x, y), shape in cells.items():
        for dx, dy, conn, _ in PROPAGATION_DIRECTIONS:
            neighbour = (x + dx, y + dy)
            if not shape & conn or neighbour not in assigned:
                continue
            if neighbour in cells and neighbour < (x, y):
                continue
            edges.append(((x, y), neighbour))
    return edges


def fix_connections(
    tracker: LoopTracker,
    group_options: list[list[GroupOption]],
) -> list[GroupOption] | None:
    """
    Picks one option per group, so that all traces form a single loop.
    """
    # Turn each group option into a list of edges.
    # A group cell connects to other group cells or to decided cells
    # around the group. All of these are trace cells known to the tracker.
    group_edges: list[list[list[Edge]]] = [
        [
            edges_of(option, tracker.parent)
            for option in options
        ]
        for options in group_options
    ]

    # At each step, the group with the fewest options that still fit is
    # handled first. Groups with a single fitting option are forced moves,
    # and a group without any fitting option means backtracking.

    remaining = set(range(len(group_options)))  # Set of group indexes
    decided: dict[int, int] = {}  # Maps group index => option to use

    def fitting(group: int) -> list[int]:
        """
        Find the indexes for the group options that would fit the current grid.
        """
        result = []
        for i, edges in enumerate(group_edges[group]):
            # Peek at the tracker to see if the edges would fit. When the tracker
            # rejects adding the edges, it will automatically rollback.
            if tracker.apply(edges):
                # The edges would fit. Rollback the tracker so we can check
                # other options from the same starting point, and register
                # the possily correct result.
                tracker.undo(len(edges))
                result.append(i)
        return result

    def search() -> bool:
        # When all groups have been processed, report back if we found the loop.
        if not remaining:
            return tracker.closed

        best_group, best_options = -1, []
        for group in remaining:
            # Check if the group fits the current grid.
            options = fitting(group)

            # No fit, report a fail.
            if not options:
                return False

            # Use the list of fitting group options if it's the first one found,
            # of if it has fewer options than the current best.
            if best_group < 0 or len(options) < len(best_options):
                best_group, best_options = group, options
                # If only one possible fitting was found, then look no further.
                if len(options) == 1:
                    break

        # Recurse into each set of options for the best group found, to find
        # the combination of groups that yields the required loop. 
        remaining.remove(best_group)
        for i in best_options:
            edges = group_edges[best_group][i]
            tracker.apply(edges)
            decided[best_group] = i
            if search():
                return True
            tracker.undo(len(edges))
            del decided[best_group]
        remaining.add(best_group)
        return False

    # Find a working combination of group options.
    found = search()
    if not found:
        return None

    # Return a list of group options
    return [group_options[g][i] for g, i in sorted(decided.items())]


if __name__ == "__main__":
    main()
