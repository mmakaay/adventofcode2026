#!/usr/bin/env python3

import sys
from collections.abc import Iterable

Barcode = str
Length = int


def main():
    total = 0
    for barcode in read_barcodes():
        best_length = find_best_program_length(barcode)
        total += best_length

    print(total)


def read_barcodes() -> Iterable[Barcode]:
    return map(str.strip, sys.stdin)


def find_best_program_length(barcode: Barcode) -> Length:
    letters = set(barcode) - {"?"}

    if len(letters) <= 1:
        return 1

    for length in range(len(letters), len(barcode)):
        for start in range(0, length):
            if len(set(barcode[start::length]) - {"?"}) > 1:
                break
        else:
            return length

    return len(barcode)
  

if __name__ == "__main__":
    main()
