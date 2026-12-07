#!/usr/bin/env python3
"""Exact rational solver for AoC 2026 Day 7 (Lava Flows)."""

import re
from collections import defaultdict, deque
from fractions import Fraction
from sympy import QQ
from sympy.polys.matrices import DomainMatrix

P_AT = re.compile(r"^([A-Z]+) is at (-?\d+),(-?\d+)$")
P_FROM = re.compile(r"^([A-Z]+) is ([+-]?\d+),([+-]?\d+) from ([A-Z]+)$")
P_BETWEEN = re.compile(r"^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$")


def parse_input(path: str):
    eqs = []
    adj = defaultdict(list)
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            idx = len(eqs)
            if m := P_AT.match(line):
                u = m.group(1)
                eqs.append(("at", u, int(m.group(2)), int(m.group(3))))
                adj[u].append(idx)
            elif m := P_FROM.match(line):
                y, dx, dy, x = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
                eqs.append(("from", y, dx, dy, x))
                adj[y].append(idx)
                adj[x].append(idx)
            elif m := P_BETWEEN.match(line):
                z, a, b = m.group(1), m.group(2), m.group(3)
                eqs.append(("between", z, a, b))
                adj[z].append(idx)
                adj[a].append(idx)
                adj[b].append(idx)
            else:
                raise ValueError(f"Unrecognized line: {line}")
    return eqs, adj


def solve_target(eqs, adj, target: str) -> tuple[int, int]:
    comp_nodes = {target}
    comp_eqs = set()
    q = deque([target])
    while q:
        u = q.popleft()
        for ei in adj[u]:
            if ei in comp_eqs:
                continue
            comp_eqs.add(ei)
            eq = eqs[ei]
            ns = [eq[1]] if eq[0] == "at" else ([eq[1], eq[4]] if eq[0] == "from" else [eq[1], eq[2], eq[3]])
            for n in ns:
                if n not in comp_nodes:
                    comp_nodes.add(n)
                    q.append(n)

    nodes = sorted(comp_nodes)
    nidx = {n: i for i, n in enumerate(nodes)}
    nvars = len(nodes)

    def solve_axis(axis: int) -> int:
        rows = []
        for ei in sorted(comp_eqs):
            eq = eqs[ei]
            row = [QQ(0)] * (nvars + 1)
            if eq[0] == "at":
                row[nidx[eq[1]]] = QQ(1)
                row[nvars] = QQ(eq[2 + axis])
            elif eq[0] == "from":
                row[nidx[eq[1]]] = QQ(1)
                row[nidx[eq[4]]] = QQ(-1)
                row[nvars] = QQ(eq[2 + axis])
            else:
                row[nidx[eq[1]]] = QQ(2)
                row[nidx[eq[2]]] -= QQ(1)
                row[nidx[eq[3]]] -= QQ(1)
            rows.append(row)
        dm = DomainMatrix(rows, (len(rows), nvars + 1), QQ)
        rref_dm, pivots = dm.rref()
        if nvars in pivots:
            raise ValueError(f"Inconsistent system for {target} axis {axis}")
        ti = nidx[target]
        if ti not in pivots:
            raise ValueError(f"Target {target} underdetermined on axis {axis}")
        r = pivots.index(ti)
        row_vals = rref_dm[r, :].to_Matrix()
        for j in range(nvars):
            if j != ti and row_vals[j] != 0:
                raise ValueError(f"Target {target} depends on free variable {nodes[j]}")
        val = Fraction(int(row_vals[nvars].p), int(row_vals[nvars].q))
        assert val.denominator == 1
        return val.numerator

    return solve_axis(0), solve_axis(1)


if __name__ == "__main__":
    eqs, adj = parse_input("aoc/2026/day07/input.txt")
    sx, sy = solve_target(eqs, adj, "SHOVEL")
    xx, xy = solve_target(eqs, adj, "X")
    print(f"Part 1 (SHOVEL): {sx},{sy}")
    print(f"Part 2 (X): {xx},{xy}")
