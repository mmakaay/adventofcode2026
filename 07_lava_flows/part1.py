#!/usr/bin/env python3

import re
import sys
import asyncio
from collections.abc import Awaitable, Callable, Iterable

Coordinate: tuple[int, int]
Rule = Callable[[], Awaitable[int]]
Rules = dict[str, Rule]

def main():
    instructions = read_instructions()
    rules = parse_instructions(instructions)
    results = asyncio.run(resolve(rules))

    x, y = results["SHOVEL"]
    print(f"SHOVEL : {x},{y}")


def read_instructions() -> Iterable[str]:
    return sys.stdin


def parse_instructions(instructions: Iterable[str]) -> Rules:
    rules: Rules = {}
    tasks: dict[str, asyncio.Task[int]] = {}

    def get(name: str) -> asyncio.Task[int]:
        if name not in rules:
            async def _not_defined():
                return 0, 0
            tasks[name] = _not_defined()

        if name not in tasks:
            tasks[name] = asyncio.ensure_future(rules[name]())
        return tasks[name]

    def parse_coordinate_rule(rule_str: str) -> Rule | None:
        matches = re.match(r"is at (\d+),(\d+)", rule_str)
        if not matches:
            return None

        async def _rule():
            return int(matches[1]), int(matches[2])

        return _rule

    def parse_delta_rule(rule_str: str) -> Rule | None:
        matches = re.match(r"is ([+-]?\d+),([+-]?\d+) from (\w+)", rule_str)
        if not matches:
            return None
        
        async def _rule():
            dx = int(matches[1])
            dy = int(matches[2])
            x, y = await get(matches[3])
            return x + dx, y + dy

        return _rule

    def parse_between_rule(rule_str: str) -> Rule | None:
        matches = re.match(r"is between (\w+) and (\w+)", rule_str)
        if not matches:
            return None

        async def _rule():
            x1, y1 = await get(matches[1])
            x2, y2 = await get(matches[2])
            return (x1 + x2) // 2, (y1 + y2) // 2

        return _rule

    for instruction in instructions:
        target, rule_str = instruction.strip().split(maxsplit=1)
        rule = (
            parse_coordinate_rule(rule_str) or
            parse_delta_rule(rule_str) or
            parse_between_rule(rule_str)
        )
        if rule:
            rules[target] = rule

    return rules


async def resolve(rules: Rules) -> dict[str, int]:
    results = await asyncio.gather(*(r() for r in rules.values()))
    return dict(zip(rules.keys(), results))


if __name__ == "__main__":
    main()
