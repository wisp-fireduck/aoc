
import sys

def solve(program):
    colors = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}
    counts = {c: program.count(c) for c in colors}
    
    current_pos = 0
    total_dist = 0
    total_chars = sum(counts.values())
    
    for _ in range(total_chars):
        best_color = None
        max_dist = -1
        
        for color, count in counts.items():
            if count > 0:
                target_idx = colors[color]
                dist = (target_idx - (current_pos % 6) - 1) % 6 + 1
                if dist > max_dist:
                    max_dist = dist
                    best_color = color
                elif dist == max_dist:
                    # Tie-breaking? The prompt says "get the instruction that would cause it to move the furthest".
                    # Usually, in AoC, if a specific rule is given, follow it.
                    # If there's a tie, let's see if the problem implies a specific tie-break.
                    # "if there aren't any 'o' instructions left, the next-best instruction would be 'r' (for distance 5), and so on."
                    # This suggests a priority based on the colors if distances are equal? 
                    # Or just any? Let's try alphabetical or a fixed order first.
                    pass
        
        total_dist += max_dist
        current_pos += max_dist
        counts[best_color] -= 1
        
    return total_dist

if __name__ == "__main__":
    program = sys.stdin.read().strip()
    if program:
        print(solve(program))
