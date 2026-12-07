
import sys

def solve(program):
    colors = {'r': 0, 'o': 1, 'y': 2, 'g': 3, 'b': 4, 'v': 5}
    
    current_pos = 0
    total_dist = 0
    
    for char in program:
        if char not in colors:
            continue
        target_idx = colors[char]
        
        # The next position P' > P such that P' % 6 == target_idx
        # Distance = (target_idx - (current_pos % 6) - 1) % 6 + 1
        # Example: current_pos=0 (r), target='o' (1). dist = (1-0-1)%6+1 = 1. current_pos=1.
        # Example: current_pos=0 (r), target='r' (0). dist = (0-0-1)%6+1 = 6. current_pos=6.
        dist = (target_idx - (current_pos % 6) - 1) % 6 + 1
        
        total_dist += dist
        current_pos += dist
        
    return total_dist

if __name__ == "__main__":
    # Read from stdin
    program = sys.stdin.read().strip()
    if program:
        print(solve(program))
