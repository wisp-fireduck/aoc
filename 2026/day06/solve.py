from collections import defaultdict, deque
from fractions import Fraction
import math
from pathlib import Path


def parse_graph(text: str):
    adj = defaultdict(set)
    for line in text.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        left, right = line.split("-")
        u = int(left)
        for v_str in right.split(","):
            v = int(v_str)
            adj[u].add(v)
            adj[v].add(u)
    return dict(adj)


def bfs_dist(adj, start):
    dist = {start: 0}
    q = deque([start])
    while q:
        u = q.popleft()
        du = dist[u]
        for v in adj[u]:
            if v not in dist:
                dist[v] = du + 1
                q.append(v)
    return dist


def reconstruct_grid(adj):
    n_nodes = len(adj)
    side = math.isqrt(n_nodes)
    assert side * side == n_nodes, f"Not a square number of nodes: {n_nodes}"

    corners = [u for u, nbrs in adj.items() if len(nbrs) == 2]
    assert len(corners) == 4, f"Expected 4 corners, found {len(corners)}"

    c0 = corners[0]
    n1, n2 = sorted(adj[c0])

    grid = [[None] * side for _ in range(side)]
    pos = {}

    def place(r, c, u):
        assert grid[r][c] is None, f"Cell ({r},{c}) already filled"
        assert u not in pos, f"Node {u} already placed"
        grid[r][c] = u
        pos[u] = (r, c)

    place(0, 0, c0)
    place(0, 1, n1)
    place(1, 0, n2)

    for c in range(2, side):
        prev = grid[0][c - 1]
        expected_deg = 2 if c == side - 1 else 3
        cands = [v for v in adj[prev] if v not in pos and len(adj[v]) == expected_deg]
        assert len(cands) == 1, f"Ambiguous top row at (0,{c}): {cands}"
        place(0, c, cands[0])

    for r in range(2, side):
        prev = grid[r - 1][0]
        expected_deg = 2 if r == side - 1 else 3
        cands = [v for v in adj[prev] if v not in pos and len(adj[v]) == expected_deg]
        assert len(cands) == 1, f"Ambiguous left col at ({r},0): {cands}"
        place(r, 0, cands[0])

    for r in range(1, side):
        for c in range(1, side):
            up = grid[r - 1][c]
            left = grid[r][c - 1]
            cands = [v for v in (adj[up] & adj[left]) if v not in pos]
            assert len(cands) == 1, f"Ambiguous cell ({r},{c}): {cands}"
            place(r, c, cands[0])

    # Verify exact graph isomorphism with the square grid
    for r in range(side):
        for c in range(side):
            u = grid[r][c]
            expected_nbrs = set()
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < side and 0 <= nc < side:
                    expected_nbrs.add(grid[nr][nc])
            assert adj[u] == expected_nbrs, f"Mismatch at ({r},{c}) node {u}"

    return grid, pos, corners


def solve_part1(text: str) -> int:
    adj = parse_graph(text)
    grid, _, corners = reconstruct_grid(adj)
    side = len(grid)
    assert side % 2 == 1
    mid = side // 2
    center = grid[mid][mid]

    # Independent cross-check via BFS distances from all 4 corners
    corner_dists = [bfs_dist(adj, c) for c in corners]
    min_max_dist = min(max(d[u] for d in corner_dists) for u in adj)
    centers_by_dist = [
        u for u in adj if max(d[u] for d in corner_dists) == min_max_dist
    ]
    assert centers_by_dist == [center]
    assert min_max_dist == side - 1
    return center


def d4_transforms():
    """All 8 orthogonal symmetries of the square grid."""
    return [
        lambda r, c: (r, c),
        lambda r, c: (r, -c),
        lambda r, c: (-r, c),
        lambda r, c: (-r, -c),
        lambda r, c: (c, r),
        lambda r, c: (c, -r),
        lambda r, c: (-c, r),
        lambda r, c: (-c, -r),
    ]


def solve_part2(text: str, anchors: dict[int, tuple[int, int]], target_id: int) -> str:
    adj = parse_graph(text)
    _, pos, _ = reconstruct_grid(adj)

    anchor_items = list(anchors.items())
    id0, (tx0, ty0) = anchor_items[0]
    r0, c0 = pos[id0]

    # Method 1: Search all 8 D4 symmetries + translation
    d4_matches = []
    for tf in d4_transforms():
        xr0, yr0 = tf(r0, c0)
        dx, dy = tx0 - xr0, ty0 - yr0
        if all(
            (tf(*pos[aid])[0] + dx, tf(*pos[aid])[1] + dy) == target_xy
            for aid, target_xy in anchor_items
        ):
            tr, tc = tf(*pos[target_id])
            d4_matches.append((tr + dx, tc + dy))

    assert len(d4_matches) == 1, f"Expected unique D4 match, got {d4_matches}"
    ans_x, ans_y = d4_matches[0]

    # Method 2: Independent exact affine linear algebra verification using 3 anchors
    (a1, (x1, y1)), (a2, (x2, y2)), (a3, (x3, y3)) = anchor_items[:3]
    u1, v1 = pos[a1]
    u2, v2 = pos[a2]
    u3, v3 = pos[a3]
    du2, dv2 = u2 - u1, v2 - v1
    du3, dv3 = u3 - u1, v3 - v1
    det = du2 * dv3 - dv2 * du3
    assert det != 0, "Anchor points are collinear!"

    # Solve [du2 dv2; du3 dv3] * [m11 m21; m12 m22] = [x2-x1 y2-y1; x3-x1 y3-y1]
    m11 = Fraction((x2 - x1) * dv3 - dv2 * (x3 - x1), det)
    m12 = Fraction(du2 * (x3 - x1) - (x2 - x1) * du3, det)
    m21 = Fraction((y2 - y1) * dv3 - dv2 * (y3 - y1), det)
    m22 = Fraction(du2 * (y3 - y1) - (y2 - y1) * du3, det)

    ut, vt = pos[target_id]
    aff_x = x1 + m11 * (ut - u1) + m12 * (vt - v1)
    aff_y = y1 + m21 * (ut - u1) + m22 * (vt - v1)
    assert aff_x == ans_x and aff_y == ans_y, (
        f"Affine mismatch: ({aff_x}, {aff_y}) vs ({ans_x}, {ans_y})"
    )

    return f"{ans_x},{ans_y}"


EXAMPLE = """\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

if __name__ == "__main__":
    ex_p1 = solve_part1(EXAMPLE)
    ex_p2 = solve_part2(EXAMPLE, {1: (11, 20), 2: (10, 22), 3: (12, 20)}, target_id=7)
    print(f"Example Part 1: {ex_p1} (expected 6)")
    print(f"Example Part 2: {ex_p2} (expected 12,22)")
    assert ex_p1 == 6
    assert ex_p2 == "12,22"

    inp = Path("/home/agent/workspace/aoc/2026/day06/input.txt").read_text()
    p1 = solve_part1(inp)
    p2 = solve_part2(inp, {1: (47, 30), 2: (29, 59), 3: (56, 35)}, target_id=2026)
    print(f"Real Input Part 1: {p1}")
    print(f"Real Input Part 2: {p2}")
