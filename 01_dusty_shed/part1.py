#!/usr/bin/env python3

import sys
from collections import Counter
from functools import reduce
from operator import mul


parts = map(int, sys.stdin)
part_counts = Counter(parts)
most_to_least = sorted(part_counts, key=part_counts.get, reverse=True)
result = reduce(mul, most_to_least[0:3])

print(result)
