#!/usr/bin/env python3

import re
import sys
import sympy as sp

equations = []
variables = set()

# Build linear equations from the input.
for line in sys.stdin:
    if m := re.match(r"(\w+) is at ([+-]?\d+),([+-]?\d+)", line):
        a, x, y = m.groups()
        coeffs = {a: 1}
        rhs = (int(x), int(y))

    elif m := re.match(r"(\w+) is ([+-]?\d+),([+-]?\d+) from (\w+)", line):
        a, x, y, b = m.groups()
        coeffs = {a: 1, b: -1}
        rhs = (int(x), int(y))

    elif m := re.match(r"(\w+) is between (\w+) and (\w+)", line):
        a, b, c = m.groups()
        coeffs = {a: 2, b: -1, c: -1}
        rhs = (0, 0)

    equations.append((coeffs, rhs))
    variables.update(coeffs)

# Build an index lookup table for the used variables.
names = sorted(variables)
index = {name: i for i, name in enumerate(names)}

# Build a full matrix for all equations.
# [a, b, c, ...n, x, y]
# a .. n = variables quotients, with quotient 0 for unused ones
# x, y = rsh
rows = []
for coeffs, (x, y) in equations:
    row = [0] * len(names)
    for name, value in coeffs.items():
        row[index[name]] = value
    rows.append(row + [x, y])

# Solve equations.
M = sp.Matrix(rows)
R, pivots = M.rref()

for what in ["SHOVEL", "X"]:
    if what in index:
        what_is_at = index.get(what)
        row = pivots.index(what_is_at)
        x, y = R[row, -2], R[row, -1]
        print(f"{what} is at {x},{y}")
