#!/usr/bin/env python3
from collections import Counter
from math import prod
from pathlib import Path

EXAMPLE = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""


def parse(text: str) -> list[int]:
    return [int(line.strip()) for line in text.splitlines() if line.strip()]


def solve_part1(ids: list[int]) -> int:
    counts = Counter(ids)
    top3 = counts.most_common(3)
    return prod(k for k, _ in top3)


def solve_part2(ids: list[int]) -> int:
    counts = Counter(ids)
    bottom3 = sorted(counts.items(), key=lambda kv: (kv[1], kv[0]))[:3]
    return prod(k for k, _ in bottom3)


def main() -> None:
    ex_ids = parse(EXAMPLE)
    ex1 = solve_part1(ex_ids)
    ex2 = solve_part2(ex_ids)
    print(f"Example Part 1: {ex1} (expected 186276) -> {'OK' if ex1 == 186276 else 'FAIL'}")
    print(f"Example Part 2: {ex2} (expected 193050) -> {'OK' if ex2 == 193050 else 'FAIL'}")
    assert ex1 == 186276
    assert ex2 == 193050

    raw = Path("input.txt").read_text(encoding="utf-8")
    ids = parse(raw)
    counts = Counter(ids)
    ordered = sorted(counts.items(), key=lambda kv: (kv[1], kv[0]))
    print(f"Total items: {len(ids)}, Unique IDs: {len(counts)}")
    print("Top 5 most common:", counts.most_common(5))
    print("Bottom 10 least common:", ordered[:10])
    print("Part 1 answer:", solve_part1(ids))
    print("Part 2 answer:", solve_part2(ids))


if __name__ == "__main__":
    main()
