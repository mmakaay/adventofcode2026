#!/usr/bin/env python3

import sys
from collections.abc import Iterable
from collections import Counter
from functools import reduce
from operator import mul

PartNumber = int
Result = int


def main():
    parts = read_part_list()
    least_common_3 = get_least_common_3(parts)
    result = compute_result(least_common_3)

    print(result)


def read_part_list() -> Iterable[PartNumber]:
    return map(int, sys.stdin)


def get_least_common_3(parts: Iterable[PartNumber]) -> list[PartNumber]:
    part_counts = Counter(parts)
    least_to_most_common = sorted(part_counts, key=part_counts.get)  # type: ignore
    return least_to_most_common[0:3]


def compute_result(parts: Iterable[PartNumber]) -> Result:
    return reduce(mul, parts)



if __name__ == "__main__":
    main()
