import sys
from boardlib import *
from collections.abc import Iterable


class LoopTracker:
    """
    Union-find over trace cells, with undo support for backtracking.

    Joining two cells that are already connected closes a loop. That is
    only allowed when the resulting loop contains every trace cell:
    it must be the one big loop. Any smaller loop is rejected.
    """

    def __init__(self, cells: Iterable[Position]):
        # Initialize the tracker with each position as its own root set.
        self.parent: dict[Position, Position] = {c: c for c in cells}
        self.size: dict[Position, int] = {c: 1 for c in self.parent}
        self.total = len(self.parent)

        # Keep track if the full loop has been closed.
        self.closed = False

        # Per successful join, the root that got attached or None when
        # the join closed the loop.
        self.history: list[Position | None] = []

    def find(self, cell: Position) -> Position:
        """
        Find the root for the provided cell.
        """
        # Walk up the parent tree, until we find the cell that is its own root.
        # This is also the root for the requested cell.
        while self.parent[cell] != cell:
            cell = self.parent[cell]
        return cell

    def join(self, a: Position, b: Position) -> bool:
        """
        Join two chains.

        Returns True when the join was successful.
        Returns False when the loop was already closed, or a loop that would
        be closed by joining is not going through all cells on the board.
        """
        root_a, root_b = self.find(a), self.find(b)

        # The two positions already are connected to the same root, so
        # the join is trying to close a loop.
        if root_a == root_b:
            # If the loop was already closed or closing would result in a
            # loop that does not span all trace cells, then joining is
            # not possible.
            if self.closed or self.size[root_a] != self.total:
                return False

            # Register closing the loop and report success.
            self.closed = True
            self.history.append(None)
            return True

        # We're joining two unconnected traces.
        # Make root_a the root of the root_b chain.
        self.parent[root_b] = root_a
        self.size[root_a] += self.size[root_b]
        # And remember for undo.
        self.history.append(root_b)
        return True

    def undo(self, count: int):
        """
        Undo the last `count` join actions.
        """
        for _ in range(count):
            root_b = self.history.pop()
            if root_b is None:
                self.closed = False
                continue
            root_a = self.parent[root_b]
            self.size[root_a] -= self.size[root_b]
            self.parent[root_b] = root_b

    def apply(self, edges: list[Edge]) -> bool:
        """
        Joins all edges, or none of them when one would close a loop too early.
        """
        for done, (a, b) in enumerate(edges):
            if not self.join(a, b):
                self.undo(done)
                return False
        return True
