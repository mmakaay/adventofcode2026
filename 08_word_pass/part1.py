#!/usr/bin/env python3

import re
import sys
from collections.abc import Iterable

Seed = str
Start = int
Length = int
PasswordSpecs = tuple[Seed, Start, Length]
Password = str


def main():
    specs = read_password_specs()
    password = find_password(specs)

    print(password)


def read_password_specs() -> PasswordSpecs:
    return parse_password_specs(sys.stdin) 


def parse_password_specs(lines: Iterable[str]) -> PasswordSpecs:
    seed, start, length = "", 0, 0
    for line in lines:
        if matches := re.match(r"Seed: (\w+)", line):
            seed = matches[1]
        elif matches := re.match(r"Password start: (\d+)", line):
            start = int(matches[1])
        elif matches := re.match(r"Password length: (\d+)", line):
            length = int(matches[1])

    return seed, start, length


def find_password(specs: PasswordSpecs) -> Password:
    seed, start, length = specs
    required_length = start + length
    step = 0
    while len(seed) < required_length:
        step, seed = extend_one_step(step, seed)

    return seed[start-1:start+length-1]


def extend_one_step(current_step: int, seed: Seed) -> tuple[int, Seed]:
    append = seed[current_step:][0:current_step+1][::-1]
    extended_seed = seed + append
    return current_step + 1, extended_seed


if __name__ == "__main__":
    main()

