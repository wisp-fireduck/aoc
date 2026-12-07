#!/usr/bin/env python3
"""AoC 2026 Day 3: Foggy Forest."""
from pathlib import Path


def solve(path="aoc/2026/day03/input.txt"):
    grid = [l.strip() for l in Path(path).read_text().splitlines() if l.strip()]
    trees = [(r, c) for r, row in enumerate(grid) for c, ch in enumerate(row) if ch == "#"]
    tree_set = set(trees)

    # Part 1: grid-aligned squares
    by_row = {}
    for r, c in trees:
        by_row.setdefault(r, []).append(c)
    p1 = 0
    for r, cols in by_row.items():
        for i in range(len(cols)):
            c1 = cols[i]
            for j in range(i + 1, len(cols)):
                c2 = cols[j]
                s = c2 - c1
                if (r + s, c1) in tree_set and (r + s, c2) in tree_set:
                    p1 += 1

    # Part 2: all squares (including rotated), unique canonical edge with dr > 0, dc >= 0
    p2 = 0
    n = len(trees)
    for i in range(n):
        r1, c1 = trees[i]
        for j in range(i + 1, n):
            r2, c2 = trees[j]
            dr, dc = r2 - r1, c2 - c1
            if dr > 0 and dc >= 0:
                if (r2 - dc, c2 + dr) in tree_set and (r1 - dc, c1 + dr) in tree_set:
                    p2 += 1

    return p1, p2


if __name__ == "__main__":
    p1, p2 = solve()
    print(f"Part 1: {p1}")
    print(f"Part 2: {p2}")
