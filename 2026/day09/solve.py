import sys
from collections import deque

COSTS = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
# Directions: 0=U, 1=D, 2=L, 3=R
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
SHAPE_TO_DIRS = {
    '|': (0, 1),
    '-': (2, 3),
    'F': (1, 3),
    '7': (1, 2),
    'L': (0, 3),
    'J': (0, 2),
}
DIRS_TO_SHAPE = {frozenset(v): k for k, v in SHAPE_TO_DIRS.items()}


class PipeSolver:
    def __init__(self, grid_lines):
        self.grid = [list(line.strip()) for line in grid_lines if line.strip()]
        self.R = len(self.grid)
        self.C = len(self.grid[0])
        self.node_id = {}
        self.coords = []
        for r in range(self.R):
            for c in range(self.C):
                if self.grid[r][c] != '#':
                    uid = len(self.coords)
                    self.node_id[(r, c)] = uid
                    self.coords.append((r, c))
        self.N = len(self.coords)

        # Build undirected edges
        self.edges = []  # list of (u, v)
        self.adj = [[] for _ in range(self.N)]  # list of (v, eid, dir_idx)
        self.edge_lookup = {}  # (u, v) -> eid
        for u, (r, c) in enumerate(self.coords):
            for d, (dr, dc) in enumerate(DIRS):
                nr, nc = r + dr, c + dc
                if (nr, nc) in self.node_id:
                    v = self.node_id[(nr, nc)]
                    if u < v:
                        eid = len(self.edges)
                        self.edges.append((u, v))
                        self.edge_lookup[(u, v)] = eid
                        self.edge_lookup[(v, u)] = eid
                    else:
                        eid = self.edge_lookup[(u, v)]
                    self.adj[u].append((v, eid, d))
        self.M = len(self.edges)

        # Edge state: 0=UNKNOWN, 1=ON, -1=OFF
        self.state = [0] * self.M
        self.on_deg = [0] * self.N
        self.unk_deg = [len(self.adj[u]) for u in range(self.N)]

        # Path endpoints for ON edges
        self.other_end = list(range(self.N))
        self.comp_len = [1] * self.N
        self.closed_loops = 0
        self.contradiction = False

    def clone(self):
        c = PipeSolver.__new__(PipeSolver)
        c.grid = self.grid
        c.R = self.R
        c.C = self.C
        c.node_id = self.node_id
        c.coords = self.coords
        c.N = self.N
        c.edges = self.edges
        c.adj = self.adj
        c.edge_lookup = self.edge_lookup
        c.M = self.M
        c.state = self.state.copy()
        c.on_deg = self.on_deg.copy()
        c.unk_deg = self.unk_deg.copy()
        c.other_end = self.other_end.copy()
        c.comp_len = self.comp_len.copy()
        c.closed_loops = self.closed_loops
        c.contradiction = self.contradiction
        return c

    def set_edge(self, eid, val, queue, no_subloop=True):
        cur = self.state[eid]
        if cur == val:
            return True
        if cur != 0:
            self.contradiction = True
            return False
        self.state[eid] = val
        u, v = self.edges[eid]
        self.unk_deg[u] -= 1
        self.unk_deg[v] -= 1
        if val == 1:
            self.on_deg[u] += 1
            self.on_deg[v] += 1
            if self.on_deg[u] > 2 or self.on_deg[v] > 2:
                self.contradiction = True
                return False
            # Update path endpoints
            eu = self.other_end[u]
            ev = self.other_end[v]
            if eu == v:
                # Closing a loop!
                length = self.comp_len[u]
                self.closed_loops += 1
                if no_subloop and length < self.N:
                    self.contradiction = True
                    return False
            else:
                new_len = self.comp_len[u] + self.comp_len[v]
                self.other_end[eu] = ev
                self.other_end[ev] = eu
                self.comp_len[eu] = new_len
                self.comp_len[ev] = new_len
                if no_subloop and new_len < self.N:
                    e_close = self.edge_lookup.get((eu, ev))
                    if e_close is not None and self.state[e_close] == 0:
                        queue.append(('edge', e_close, -1))
        if self.on_deg[u] + self.unk_deg[u] < 2 or self.on_deg[v] + self.unk_deg[v] < 2:
            self.contradiction = True
            return False
        queue.append(('node', u, 0))
        queue.append(('node', v, 0))
        return True

    def init_from_grid(self, no_subloop=True):
        q = deque()
        for u, (r, c) in enumerate(self.coords):
            ch = self.grid[r][c]
            if ch in SHAPE_TO_DIRS:
                req_dirs = set(SHAPE_TO_DIRS[ch])
                found_dirs = set()
                for v, eid, d in self.adj[u]:
                    if d in req_dirs:
                        found_dirs.add(d)
                        q.append(('edge', eid, 1))
                    else:
                        q.append(('edge', eid, -1))
                if found_dirs != req_dirs:
                    self.contradiction = True
                    return False
            else:
                q.append(('node', u, 0))
        return self.propagate(q, no_subloop=no_subloop)

    def propagate(self, q, no_subloop=True):
        while q:
            kind, idx, val = q.popleft()
            if kind == 'edge':
                if not self.set_edge(idx, val, q, no_subloop=no_subloop):
                    return False
            else:
                u = idx
                od = self.on_deg[u]
                ud = self.unk_deg[u]
                if od > 2 or od + ud < 2:
                    self.contradiction = True
                    return False
                if ud > 0:
                    if od == 2:
                        for v, eid, d in self.adj[u]:
                            if self.state[eid] == 0:
                                q.append(('edge', eid, -1))
                    elif od + ud == 2:
                        for v, eid, d in self.adj[u]:
                            if self.state[eid] == 0:
                                q.append(('edge', eid, 1))
        return not self.contradiction

    def get_cost(self):
        total = 0
        known = 0
        for u, (r, c) in enumerate(self.coords):
            if self.on_deg[u] == 2:
                dirs_on = frozenset(d for v, eid, d in self.adj[u] if self.state[eid] == 1)
                shape = DIRS_TO_SHAPE[dirs_on]
                total += COSTS[shape] * (1 + r + 1000 * c)
                known += 1
        return total, known

    def verify_single_loop(self):
        if any(d != 2 for d in self.on_deg):
            return False, "Not all degree 2"
        # Traverse from node 0
        visited = set()
        curr = 0
        prev = -1
        while True:
            visited.add(curr)
            nxt = None
            for v, eid, d in self.adj[curr]:
                if self.state[eid] == 1 and v != prev:
                    nxt = v
                    break
            if nxt is None:
                return False, "Dead end"
            if nxt == 0:
                break
            if nxt in visited:
                return False, f"Subloop of size {len(visited)}"
            prev, curr = curr, nxt
        return len(visited) == self.N, f"Visited {len(visited)}/{self.N}"

    def print_stats(self, label=""):
        cost, known = self.get_cost()
        unk_edges = sum(1 for s in self.state if s == 0)
        print(f"[{label}] N={self.N}, known_nodes={known}/{self.N}, unk_edges={unk_edges}/{self.M}, cost={cost}, contradiction={self.contradiction}")


if __name__ == '__main__':
    filepath = sys.argv[1] if len(sys.argv) > 1 else 'input.txt'
    with open(filepath, 'r', encoding='utf-8') as f:
        grid = f.readlines()

    s1 = PipeSolver(grid)
    s1.init_from_grid(no_subloop=False)
    p1, _ = s1.get_cost()

    s2 = PipeSolver(grid)
    s2.init_from_grid(no_subloop=True)
    p2, known = s2.get_cost()
    ok, msg = s2.verify_single_loop()
    assert known == s2.N and ok, f'Single-loop verification failed: {known}/{s2.N}, {msg}'

    print(f'Part 1: {p1}')
    print(f'Part 2: {p2} (verified: {msg})')
