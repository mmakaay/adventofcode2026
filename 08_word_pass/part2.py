#!/usr/bin/env python3

import re
import sys
from collections.abc import Iterable
from math import isqrt

Seed = str
Start = int
Length = int
PasswordSpecs = tuple[Seed, Start, Length]
Password = str
Character = str


def main():
    seed, start, length = read_password_specs()
    real_specs = seed, start + 100_000_000_000_000, length
    password = find_password(real_specs)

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
    L = len(seed)

    def get_seed_char_at(x: int) -> Character: 
        while x >= L:
            n = (isqrt(8 * (x - L) + 1) + 1) // 2
            x = L - x - 2 + (3 + n) * n // 2
        return seed[x]

    password_range = range(start - 1, start - 1 + length)
    password = "".join(get_seed_char_at(x) for x in password_range)

    return password


if __name__ == "__main__":
    main()

