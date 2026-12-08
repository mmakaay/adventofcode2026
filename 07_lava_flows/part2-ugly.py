#!/usr/bin/env python3

import sys
import re

Coordinate = tuple[int, int]

# The origin. Fixed positions are stored as an offset from this virtual
# name, so "A is at 10,20" is the same as "A is +10,+20 from @".
# Since "@" sorts before any other name of length 1, it always ends up as
# the root of its group, so "is A known?" equals "is A's root @?".
ORIGIN = "@"

# ----------------------------------------------------------------------
# Read in the input
# ----------------------------------------------------------------------

fixed: dict[str, Coordinate] = {}
between: dict[str, list[tuple[str, str]]] = {}
offsets: list[tuple[str, str, Coordinate]] = []

for line in sys.stdin:
    if m := re.match(r"(\w+) is at ([+-]?\d+),([+-]?\d+)", line):
        fixed[m[1]] = (int(m[2]), int(m[3]))
    elif m := re.match(r"(\w+) is between (\w+) and (\w+)", line):
        between.setdefault(m[1], []).append((m[2], m[3]))
    elif m := re.match(r"(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)", line):
        offsets.append((m[1], m[4], (int(m[2]), int(m[3]))))
    elif line.strip():
        raise ValueError(f"Cannot parse input: {line!r}")

# ----------------------------------------------------------------------
# Shifted union (weighted union-find)
# ----------------------------------------------------------------------
#
# An alias is no longer only "A is the same as B", but "A is B plus some
# offset". So alias[drop] = (keep, (dx, dy)) means: drop = keep + (dx, dy).
# A plain alias is simply one with offset (0, 0).
#
# All names that are linked this way form a group, with one root name.
# Every member of the group is known as: member = root + offset.

alias: dict[str, tuple[str, Coordinate]] = {}


def unalias(n: str) -> tuple[str, Coordinate]:
    """Return (root, offset) such that n = root + offset."""
    dx, dy = 0, 0
    while n in alias:
        n, (ox, oy) = alias[n]
        dx, dy = dx + ox, dy + oy
    return n, (dx, dy)


def register_alias(a: str, b: str, d: Coordinate = (0, 0)) -> bool:
    """Register a = b + d. Returns True when this taught us something new."""
    ra, (ax, ay) = unalias(a)  # a = ra + (ax, ay)
    rb, (bx, by) = unalias(b)  # b = rb + (bx, by)
    # So: ra + (ax, ay) = rb + (bx, by) + d
    #     ra = rb + (bx + dx - ax, by + dy - ay)
    shift = (bx + d[0] - ax, by + d[1] - ay)
    if ra == rb:
        # Same group already: this rule must agree with what we know.
        if shift != (0, 0):
            raise ValueError(f"Conflict: {a} = {b} + {d}, but group says otherwise ({shift})")
        return False
    keep, drop = sorted((ra, rb), key=lambda n: (len(n), n))  # keeps "@", then "X"
    if drop == ra:
        alias[ra] = (rb, shift)  # ra = rb + shift
    else:
        alias[rb] = (ra, (-shift[0], -shift[1]))  # rb = ra - shift
    return True


def position(n: str) -> Coordinate | None:
    """The position of n, when its group is connected to the origin."""
    root, offset = unalias(n)
    return offset if root == ORIGIN else None


# Fixed positions and offsets are both "A is B plus something", so they
# go straight into the shifted union. After this, all the knowledge from
# fixed and offsets lives in the alias map.
for a, pos in fixed.items():
    register_alias(a, ORIGIN, pos)
for a, b, d in offsets:
    register_alias(a, b, d)

changed = True
while changed:
    changed = False

    # ----------------------------------------------------------------------
    # Find aliases
    # ----------------------------------------------------------------------

    # (A) Between:
    # - RHTC is between QNCRK and X
    # - RHTC is between WFFG and QNCRK
    # Becomes:
    # - X = WFFG (alias that can be simplified)
    # - RHTC is between QNCRK and X
    #
    # Also:
    # - ABC is between YZ and YZ
    # Becomes:
    # - YZ = ABC (alias)
    between_reverse: dict[tuple[str, str], list[str]] = {}
    for src, pairs in between.items():
        for i in range(len(pairs)):
            if pairs[i][0] == pairs[i][1]:
                changed |= register_alias(src, pairs[i][0])
            between_reverse.setdefault(pairs[i], []).append(src)
            for j in range(i + 1, len(pairs)):
                p, q = set(pairs[i]), set(pairs[j])
                if len(common := p & q) == 1:
                    (a,), (b,) = p - common, q - common
                    changed |= register_alias(a, b)

    # (B) Between:
    # - KG is between BTHP and PCM
    # - NNWC is between BTHP and PCM
    # Becomes:
    # - KG = NNWC (alias)
    # - KG is between BTHP and PCM
    for (p, q), targets in between_reverse.items():
        for a, b in zip(targets, targets[1:]):
            changed |= register_alias(a, b)

    # (C) Offset
    # - SGWN is +76,-119 from PSVF
    # - PWGPF is +76,-119 from PSVF
    # Becomes:
    # - SGWN = PWGPF
    # - SGWN is +76,-119 from PSVF
    #
    # (D) Offset
    # - BGFD is +152,-15 from DC
    # - BGFD is +152,-15 from KV
    # Becomes:
    # - DC = KV
    # - BGFD is +152,-15 from DC
    #
    # Both (C) and (D) are now handled by the shifted union: all offsets
    # were registered as aliases before this loop, and two members of the
    # same group are always related through their common root.

    # (E) Between, with two names in the same group:
    # - A is between B and C
    # - A = R + oa and B = R + ob (same group R)
    # Becomes:
    # - C = 2A - B = A + (oa - ob)
    # And likewise for the other combinations. When B and C share a group:
    # - A = floor((B + C) / 2) = R + floor((ob + oc) / 2)
    #   (exact, because R + R is always even)
    for a, pairs in between.items():
        for b, c in pairs:
            (ra, oa), (rb, ob), (rc, oc) = unalias(a), unalias(b), unalias(c)
            if ra == rb != rc:
                changed |= register_alias(c, a, (oa[0] - ob[0], oa[1] - ob[1]))
            elif ra == rc != rb:
                changed |= register_alias(b, a, (oa[0] - oc[0], oa[1] - oc[1]))
            elif rb == rc != ra:
                mx, my = (ob[0] + oc[0]) // 2, (ob[1] + oc[1]) // 2
                changed |= register_alias(a, rb, (mx, my))

    # Now rewrite the between rules through the group roots. Rules that
    # name the same group three times carry no new information anymore
    # (case (E) already used them), so they can be dropped.
    new_between: dict[str, set[tuple[str, str]]] = {}
    for a, pairs in between.items():
        for b, c in pairs:
            roots = {unalias(n)[0] for n in (a, b, c)}
            if len(roots) > 1:
                new_between.setdefault(a, set()).add(tuple(sorted((b, c))))
    new_between = {a: sorted(pairs) for a, pairs in new_between.items()}
    if new_between != between:
        between = new_between
        changed = True

# ----------------------------------------------------------------------
# Final step: elimination over the remaining groups
# ----------------------------------------------------------------------
#
# What's left are between rules that link different groups. Each one is a
# linear equation over the group roots:
# - A is between B and C, with A = Ra + oa, B = Rb + ob, C = Rc + oc
# - 2A = B + C
# Becomes:
# - 2 Ra - Rb - Rc = ob + oc - 2 oa
# The origin "@" is the constant 0, so it drops out of the left side.
# Combining equations to eliminate shared roots (Gauss-Jordan) is the
# general version of the patterns (A), (B) and (E) above.
#
# Note: this treats the midpoint as exact (no floor), same as (E).

from fractions import Fraction

Equation = tuple[dict[str, Fraction], Fraction, Fraction]  # sum(c * root) = (x, y)

equations: list[Equation] = []
for a, pairs in between.items():
    for b, c in pairs:
        coeffs: dict[str, Fraction] = {}
        rx, ry = Fraction(0), Fraction(0)
        for n, k in ((a, 2), (b, -1), (c, -1)):
            root, (ox, oy) = unalias(n)
            rx, ry = rx - k * ox, ry - k * oy
            if root != ORIGIN:
                coeffs[root] = coeffs.get(root, Fraction(0)) + k
        equations.append(({r: v for r, v in coeffs.items() if v}, rx, ry))

# pivots[root] = (other coeffs, x, y) meaning: root + sum(c * other) = (x, y)
pivots: dict[str, Equation] = {}


def substitute(eq: Equation, root: str, row: Equation) -> Equation:
    """Eliminate root from eq, using row (which has root with coefficient 1)."""
    coeffs, rx, ry = eq
    if root not in coeffs:
        return eq
    coeffs = dict(coeffs)
    f = coeffs.pop(root)
    rc, px, py = row
    for r, v in rc.items():
        coeffs[r] = coeffs.get(r, Fraction(0)) - f * v
        if not coeffs[r]:
            del coeffs[r]
    return coeffs, rx - f * px, ry - f * py


for eq in equations:
    for root, row in pivots.items():
        eq = substitute(eq, root, row)
    coeffs, rx, ry = eq
    if not coeffs:
        if rx or ry:
            raise ValueError(f"Conflict in between rules (residual {rx},{ry})")
        continue
    root = min(coeffs)
    f = coeffs.pop(root)
    row = ({r: v / f for r, v in coeffs.items()}, rx / f, ry / f)
    pivots = {r: substitute(other, root, row) for r, other in pivots.items()}
    pivots[root] = row


def solve(n: str) -> Coordinate | None:
    """Position of n: its root's position (from elimination) plus its offset."""
    root, (ox, oy) = unalias(n)
    if root == ORIGIN:
        return ox, oy
    if root in pivots and not pivots[root][0]:
        _, x, y = pivots[root]
        if x.denominator == 1 and y.denominator == 1:
            return int(x) + ox, int(y) + oy
    return None


x, y = solve("X")
print(f"{x},{y}")
print("Ahhr yeah baby, finally!!!")
print("However... I ended up with linear equations.")
print("It doesn't resolve by following rules.")
print("In that case, let's make it an actual linear equation solve")
print("Soon in this theater: a new part2.py.")
