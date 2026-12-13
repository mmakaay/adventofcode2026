#!/usr/bin/env python3
#
# Abandoned this solution. It works by pure reverse engineering,
# starting at 2026 and generating values back from there by
# executing the functions in reverse. This works for the example
# input, but it blows up for the real input, due to exponential
# growth of the value space.

import sys
from collections.abc import Iterator

def reverse_acc_plus_value(acc, value) -> Iterator[int]:
    yield acc - value


def reverse_acc_plus_value_if_lt(acc, value, border) -> Iterator[int]:
    if acc >= border:
        yield acc
    if (acc - value) < border:
        yield acc - value


def reverse_acc_plus_value_if_gt(acc, value, border) -> Iterator[int]:
    if acc <= border:
        yield acc
    if (acc - value) > border:
        yield acc - value


def reverse_value_minus_acc(value, acc) -> Iterator[int]:
    yield value - acc


def reverse_value_minus_acc_if_lt(value, acc, border) -> Iterator[int]:
    if acc >= border:
        yield acc
    if (value - acc) < border:
        yield value - acc


def reverse_value_minus_acc_if_gt(value, acc, border) -> Iterator[int]:
    if acc <= border:
        yield acc
    if (value - acc) > border:
        yield value - acc



program = [line for line in sys.stdin]


queue = [2026]
while program:
    statement = program.pop()
    tokens = statement.split()
    new_queue = []
    for acc in queue:
        start_acc = acc
        if tokens[2] == "acc":
            value = int(tokens[4])
            if len(tokens) == 9:
                border = int(tokens[8])
                if tokens[7] == "<":
                    options = list(reverse_acc_plus_value_if_lt(acc, value, border))
                else:
                    options = list(reverse_acc_plus_value_if_gt(acc, value, border))
            else:
                options = list(reverse_acc_plus_value(acc, value))

        else:
            value = int(tokens[2])
            if len(tokens) == 9:
                border = int(tokens[8])
                if tokens[7] == "<":
                    options = list(reverse_value_minus_acc_if_lt(value, acc, border))
                else:
                    options = list(reverse_value_minus_acc_if_gt(value, acc, border))
            else:
                options = list(reverse_value_minus_acc(value, acc))

        new_queue.extend(options)
    queue = new_queue
    print(len(queue), len(set(queue)))

print(len(queue), sorted(queue))

