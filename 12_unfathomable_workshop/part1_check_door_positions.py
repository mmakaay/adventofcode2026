#!/usr/bin/env python3
"""
Check the assumption that every room has at most four useful doors:
the center of its N, E, S and W sides. We can't really check for
every possible level (way too big), but this script will check for
the first recursion level of each room. If all those are using
center doors, I'm pretty sure the recursive levels will work out too.

Spoiler: checked and succes!
"""

from collections import Counter
import sys

X = Y = int
XY = tuple[X, Y]
Name = str
Grid = list[str]

DIRECTIONS: list[XY] = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def main():
    recursive, mundane = read_rooms()

    all_ok = True

    for name in recursive:
        grid = expand(name, recursive, mundane)
        ok = report(name, grid)
        all_ok = all_ok and ok

    if all_ok:
        print("YAY! :-)")


def read_rooms() -> tuple[dict[Name, Grid], dict[Name, Grid]]:
    sections = sys.stdin.read().strip().split("\n\n")
    recursive: dict[Name, Grid] = {}
    mundane: dict[Name, Grid] = {}
    for i in range(0, len(sections), 3):
        name = sections[i].split('"')[1]
        recursive[name] = sections[i + 1].split("\n")
        mundane[name] = sections[i + 2].split("\n")
    return recursive, mundane


def expand(name: Name, recursive: dict[Name, Grid], mundane: dict[Name, Grid]) -> Grid:
    result: Grid = []
    for row_of_names in recursive[name]:
        children = [mundane[child] for child in row_of_names]
        for line in range(len(children[0])):
            result.append("".join(child[line] for child in children))
    return result


def label_areas(grid: Grid) -> dict[XY, int]:
    """
    Gives every empty cell the id of the connected area it belongs to.
    By doing this, after this it is easy to see if two exits are
    connected to each other.
    """
    size = len(grid)
    area_of: dict[XY, int] = {}
    next_id = 0
    for y in range(size):
        for x in range(size):
            if grid[y][x] != "." or (x, y) in area_of:
                continue
            next_id += 1
            area_of[(x, y)] = next_id
            stack = [(x, y)]
            while stack:
                cx, cy = stack.pop()
                for dx, dy in DIRECTIONS:
                    nx, ny = cx + dx, cy + dy
                    if (
                        0 <= nx < size and 0 <= ny < size
                        and grid[ny][nx] == "."
                        and (nx, ny) not in area_of
                    ):
                        area_of[(nx, ny)] = next_id
                        stack.append((nx, ny))

    return area_of


def report(name: Name, grid: Grid) -> bool:
    # How many openings each area has. An opening is live when its area has 2
    # or more openings.
    area_of = label_areas(grid)
    openings = get_all_border_openings(grid)
    openings_per_area = Counter(area_of[p] for p in openings)
    live = [p for p in openings if openings_per_area[area_of[p]] > 1]

    # Check if all live doors are center doors.
    size = len(grid)
    center_doors = get_center_doors(size)
    live_doors = "".join(center_doors[p] for p in live if p in center_doors) or "-"
    unexpected = [p for p in live if p not in center_doors]

    status = "ok" if not unexpected else f"UNEXPECTED live openings: {unexpected}"
    print(
        f"room {name!r}: {size}x{size}, {len(openings)} openings, "
        f"{len(live)} live, live doors: {live_doors}  {status}"
    )
    return not unexpected


def get_all_border_openings(grid: Grid) -> list[XY]:
    size = len(grid)
    border = (
        {(x, 0) for x in range(size)}
        | {(x, size - 1) for x in range(size)}
        | {(0, y) for y in range(size)}
        | {(size - 1, y) for y in range(size)}
    )
    return sorted((x, y) for x, y in border if grid[y][x] == ".")


def get_center_doors(size: int) -> dict[XY, str]:
    mid = size // 2
    return {(mid, 0): "N", (size - 1, mid): "E", (mid, size - 1): "S", (0, mid): "W"}



if __name__ == "__main__":
    main()
