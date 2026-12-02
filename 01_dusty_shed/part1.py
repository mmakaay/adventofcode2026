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
    most_common_3 = get_most_common_3(parts)
    result = compute_result(most_common_3)

    print(result)


def read_part_list() -> Iterable[PartNumber]:
    return map(int, sys.stdin)


def get_most_common_3(parts: Iterable[PartNumber]) -> list[PartNumber]:
    part_counts = Counter(parts)
    most_common_3 = [p for p, _ in part_counts.most_common(3)]
    return most_common_3


def compute_result(parts: Iterable[PartNumber]) -> Result:
    return reduce(mul, parts)



if __name__ == "__main__":
    main()
