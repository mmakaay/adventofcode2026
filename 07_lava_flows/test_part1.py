import asyncio
import pytest
from part1 import parse_instructions, resolve


@pytest.fixture
def example() -> list[str]:
    with open("example.txt") as f:
        return list(f)


async def test_main(example):
    rules = parse_instructions(example)
    results = await resolve(rules)
    assert results["SHOVEL"] == (10185, 13797)

