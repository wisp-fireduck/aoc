import sys

def solve():
    try:
        with open('aoc/2026/day04/input.txt', 'r') as f:
            # Part 2: The input is one giant barcode
            s = "".join(line.strip() for line in f if line.strip())
    except FileNotFoundError:
        print("Input file not found.")
        return

    n = len(s)
    # Try every possible instruction length L from 1 to n
    for l in range(1, n + 1):
        possible = True
        # For each position in the instruction sequence
        for i in range(l):
            # Collect all known colors that must be the same
            known_colors = set()
            for j in range(i, n, l):
                if s[j] != '?':
                    known_colors.add(s[j])
            
            # If there's more than one distinct known color, L is not possible
            if len(known_colors) > 1:
                possible = False
                break
        
        if possible:
            print(l)
            return

if __name__ == "__main__":
    solve()
