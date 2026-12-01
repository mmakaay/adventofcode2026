#!/usr/bin/env python3

import sys
from collections import Counter
from functools import reduce
from operator import mul


parts = map(int, sys.stdin)
part_counts = Counter(parts)
most_common_3 = [p for p, _ in part_counts.most_common(3)]
result = reduce(mul, most_common_3)

print(result)
