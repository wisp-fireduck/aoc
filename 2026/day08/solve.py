import math
import sys


def parse_input(filepath: str) -> tuple[str, int, int]:
    seed = ""
    start = 0
    length = 0
    with open(filepath, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            key, val = line.split(":", 1)
            key = key.strip().lower()
            val = val.strip()
            if key == "seed":
                seed = val
            elif key == "password start":
                start = int(val)
            elif key == "password length":
                length = int(val)
    return seed, start, length


def get_char(idx: int, seed: str) -> str:
    """Resolve 0-indexed character at position `idx` without expanding the string."""
    seed_len = len(seed)
    while idx >= seed_len:
        x = idx - seed_len
        # Step n appends n characters at indices [seed_len + n*(n-1)//2, seed_len + n*(n+1)//2)
        n = (math.isqrt(1 + 8 * x) - 1) // 2 + 1
        prev_len = seed_len + (n - 1) * n // 2
        offset = idx - prev_len
        # Reversed slice of [n-1 .. 2n-2]
        idx = (2 * n - 2) - offset
    return seed[idx]


def extract_password(seed: str, start_1idx: int, length: int) -> str:
    return "".join(get_char(i, seed) for i in range(start_1idx - 1, start_1idx - 1 + length))


def main() -> None:
    filepath = sys.argv[1] if len(sys.argv) > 1 else "input.txt"
    seed, start, length = parse_input(filepath)
    p1 = extract_password(seed, start, length)
    p2 = extract_password(seed, 10**14 + start, length)
    print(f"Part 1: {p1}")
    print(f"Part 2: {p2}")


if __name__ == "__main__":
    main()
