#!/usr/bin/env python3
"""
Naive strategy:

Running the program backwards from 2026 one value at a time is hopeless:
every conditional line can produce two predecessors, so the number of
candidates roughly doubles per conditional program line. Example:

    statement  : acc = acc + 5 if acc < 22
    input      : acc = 24
    candidates : acc = 24 / acc = 19

In `part2-tooslow.py`, I have implemented naive reverse engineering, tracing
back numbers one at a time. That implementation works for the example (of
course it does, Eric likes to torture), but on the real input we get no
answer within the life time of the universe, because of the above.

Strategy for this implementation:

The candidates are not scattered randomly. Every line performas either "acc + c"
or "c - acc", and both map a run of consecutive numbers onto another run of
consecutive numbers. For example.

    statement  : acc = acc + 10
    input      : acc = [20, 21, 22, 23, 24]
    candidates : acc = [10, 11, 12, 13, 14]

So without conditionals, consecutive numbers always stay consecutive numbers
when no conditional is involved. Conditionals can split up a consecutive
list of numbers into multiple consecutive lists of candidates. Example:

    statement  : acc = acc + -10 if acc < 22
    input      : acc = [20, 21, 22, 23, 24]
    candidates : acc1 = [15, 16] / acc2 = [22, 23, 24]

Based on this, instead of tracking single numbers, we can also track
interval of numbers (only storing each interval's lower and upper bound),
and work back from starting interval (2026, 2026).

So instead of tracking single values, we track a list of sorted intervals
(low, high), meaning "every integer from low up to and including high", and walk
the program backwards, line by line. At the end we add up the interval
lengths.
"""

import sys
from collections.abc import Iterable
from dataclasses import dataclass

TARGET = 2026

# Conditions like "if acc < 460" cover a half-open interval of numbers.
# In the example, numbers range from negative infinity to 460. INF gives us a
# convenient way to write those as ordinary interval. Note that we would
# be actualy counting from infinity, it is merely an interval bound that can
# be used to overlay intervals in an easy way. E.g.
#
#   (-INF, 460)
#   (300, INF)
#   ------------ overlay
#   (300, 460)
#
INF = float("inf")

# An inclusive range of integers: (low, high) means low, low+1, ..., high.
# The bounds may be -INF / INF for ranges that are unbounded on one side.
Interval = tuple[float, float]

# We have statements that don't use a conditional. These apply to any
# number, which we can conveniently express as minus to positive infinity.
# When overlaying with another range, the other range will be used in full.
#
#   (300, 460)
#   (-INF, +INF)
#   ------------- overlay
#   (300, 360)
# 
EVERYTHING: Interval = (-INF, +INF)

@dataclass
class Instruction:
    """
    One line of the program, in a normalized shape:
    
      acc = sign * acc + value whenever acc lies in `applies_to`

    Example translations:

      acc = acc + 48          => sign=+1, value=48,   applies_to=EVERYTHING
      acc = 1538 - acc        => sign=-1, value=1538, applies_to=EVERYTHING
      acc = ... if acc < 460  => ..., applies_to=(-INF, 459)
      acc = ... if acc > 1055 => ..., applies_to=(1056, INF)
    """
    sign: int
    value: int
    applies_to: Interval

Candidates = list[Interval]
Program = list[Instruction]


def main():
    program = read_program()
    result = count_starting_values(program, TARGET)

    print(result)


def read_program() -> Program:
    return [parse_instruction(line) for line in sys.stdin]


def parse_instruction(line: str) -> Instruction:
    tokens = line.split()

    # "acc = acc + 48 ..."  vs  "acc = 1538 - acc ..."
    if tokens[2] == "acc":
        sign, value = +1, int(tokens[4])
    else:
        sign, value = -1, int(tokens[2])

    # Optional trailing "if acc < N" / "if acc > N" (tokens 5 to 8).
    if len(tokens) == 9:
        compare, border = tokens[7], int(tokens[8])
        # Integers only says the assignment, so "< N" means "<= N-1" and
        # "> N" means ">= N+1".
        applies_to = (-INF, border - 1) if compare == "<" else (border + 1, INF)
    else:
        applies_to = EVERYTHING

    return Instruction(sign, value, applies_to)


def count_starting_values(program: Program, target: int) -> int:
    # After the last line acc must be exactly the target: a one-value interval.
    # Walking backwards, `candidates` holds every acc value at that point in
    # the program that still leads to the target.
    candidates: Candidates = [(target, target)]

    for instruction in reversed(program):
        previous: Candidates = []
        for interval in candidates:
            previous.extend(predecessors(instruction, interval))
        candidates = merge_adjacent(previous)

    # Each interval holds high - low + 1 integers.
    return int(sum(high - low + 1 for low, high in candidates))


def predecessors(instruction: Instruction, after: Interval) -> Candidates:
    """
    All `before` acc intervals before `instruction` that land in the
    `after` interval once the instruction has run.
    """
    candidates: Candidates = []

    # Add the interval that applies when the conditional matches.
    # First, find the before interval, ignoring the conditional.
    before = reverse_instruction(instruction, after)
    # Second, filter down the before interval to match the conditional.
    applied = intersect(before, instruction.applies_to)
    if applied:
        candidates.append(applied)

    # For an unconditional line, we done at this point.
    if instruction.applies_to == EVERYTHING:
        return candidates

    # Add intervals that applies when the conditional does not match. For
    # these, the before value is the same as the after value. We look at
    # all numbers below and all numbers above the applies_to space for the
    # instruction, and and keep the numbers that lead to a number inside the
    # `after` interval.
    low, high = instruction.applies_to
    for outside in [(-INF, low - 1), (high + 1, INF)]:
        skipped = intersect(after, outside)
        if skipped:
            candidates.append(skipped)

    # Note: the candidates never overlap, since above we have explicitly
    # grouped them inside and outside the `applied_to` interval. Therefore,
    # we never count a value twice, deduplication is not required.
    return candidates


def reverse_instruction(instruction: Instruction, after: Interval) -> Interval:
    """
    Given the values that came out of the instruction, return the values that
    went in, ignoring the condition.

        plus  : new = old + c   =>   old = new - c   (old/c order kept)
        minus : new = c - old   =>   old = c - new   (old/c order flipped)
    """
    low, high = after
    c = instruction.value
    if instruction.sign == +1:
        return (low - c, high - c)
    return (c - high, c - low)


def intersect(a: Interval, b: Interval) -> Interval | None:
    """
    The overlap of two intervals, or None if they don't overlap.

      (10, 20)               (10, 20)
      (15, +INF)             (30, 40)
      ---------- overlap     --------- overlap
      (15, 20)               None
    """
    low, high = max(a[0], b[0]), min(a[1], b[1])
    return (low, high) if low <= high else None


def merge_adjacent(intervals: Iterable[Interval]) -> Candidates:
    """
    Join intervals like (3, 5) and (6, 9) into (3, 9).

    This isn't needed for a correct count, but without it the list would grow
    with every conditional line, and we end up with the scaling issues as when
    recording the individual numbers.
    """
    merged: Candidates = []
    for low, high in sorted(intervals):
        if merged and low == merged[-1][1] + 1:
            merged[-1] = (merged[-1][0], high)
        else:
            merged.append((low, high))
    return merged


if __name__ == "__main__":
    main()
