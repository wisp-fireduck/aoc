import re
import numpy as np

def parse_input(lines):
    absolute = {} 
    relative = [] 
    midpoints = [] 

    for line in lines:
        line = line.strip()
        if not line: continue
        
        if " is at " in line:
            name, coords = line.split(" is at ")
            x, y = map(int, coords.split(','))
            absolute[name] = (x, y)
        elif " is between " in line:
            name, rest = line.split(" is between ")
            n1, n2 = rest.split(" and ")
            midpoints.append((name, n1, n2))
        elif " is " in line and " from " in line:
            match = re.match(r"(.+?) is ([+-]?\d+),([+-]?\d+) from (.+)", line)
            if match:
                name, dx, dy, target = match.groups()
                relative.append((name, target, int(dx), int(dy)))
    
    return absolute, relative, midpoints

def solve_dim(absolute_vals, relative_vals, midpoint_vals):
    # Find all unique names
    all_names = set(absolute_vals.keys())
    for n, t, d in relative_vals:
        all_names.add(n)
        all_names.add(t)
    for n, n1, n2 in midpoint_vals:
        all_names.add(n)
        all_names.add(n1)
        all_names.add(n2)
    
    name_to_idx = {name: i for i, name in enumerate(sorted(all_names))}
    num_vars = len(all_names)
    
    A = []
    B = []
    
    # x_i = C
    for name, val in absolute_vals.items():
        row = [0.0] * num_vars
        row[name_to_idx[name]] = 1.0
        A.append(row)
        B.append(float(val))
        
    # x_i - x_j = dx
    for n, t, d in relative_vals:
        row = [0.0] * num_vars
        row[name_to_idx[n]] = 1.0
        row[name_to_idx[t]] = -1.0
        A.append(row)
        B.append(float(d))
        
    # 2*x_i - x_j - x_k = 0
    for n, n1, n2 in midpoint_vals:
        row = [0.0] * num_vars
        row[name_to_idx[n]] = 2.0
        row[name_to_idx[n1]] = -1.0
        row[name_to_idx[n2]] = -1.0
        A.append(row)
        B.append(0.0)
        
    # Solve the system Ax = B
    # Use least squares in case it's overdetermined or underdetermined
    res, residuals, rank, s = np.linalg.lstsq(A, B, rcond=None)
    
    return {name: res[name_to_idx[name]] for name in all_names}

def solve():
    with open('input.txt', 'r') as f:
        lines = f.readlines()
    
    absolute, relative, midpoints = parse_input(lines)
    
    # Separate X and Y
    abs_x = {n: c[0] for n, c in absolute.items()}
    abs_y = {n: c[1] for n, c in absolute.items()}
    rel_x = [(n, t, dx) for n, t, dx, dy in relative]
    rel_y = [(n, t, dy) for n, t, dx, dy in relative]
    mid_x = [(n, n1, n2) for n, n1, n2 in midpoints]
    mid_y = [(n, n1, n2) for n, n1, n2 in midpoints]
    
    coords_x = solve_dim(abs_x, rel_x, mid_x)
    coords_y = solve_dim(abs_y, rel_y, mid_y)
    
    final_coords = {name: (coords_x[name], coords_y[name]) for name in coords_x}
    return final_coords

if __name__ == "__main__":
    res = solve()
    with open('coords.txt', 'w') as f:
        for name in sorted(res.keys()):
            f.write(f"{name}: {res[name][0]:.2f}, {res[name][1]:.2f}\n")
    
    if 'SHOVEL' in res:
        print(f"SHOVEL: {res['SHOVEL']}")
    if 'X' in res:
        print(f"X: {res['X']}")
