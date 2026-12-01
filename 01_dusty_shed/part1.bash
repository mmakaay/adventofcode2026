#!/usr/bin/env bash

cat \
    | sort \
    | uniq -c \
    | sort -n \
    | tail -3 \
    | awk '{product = (NR == 1 ? $2 : product * $2)} END {print product}'

