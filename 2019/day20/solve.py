#!/usr/bin/env python3
"""D20 Donut Maze P1: BFS from AA to ZZ. Warp portals cost 1 step."""
import sys
from collections import deque

def parse(path):
    rows = [l.rstrip('\n') for l in open(path)]
    W = max(len(r) for r in rows)
    grid = [r.ljust(W) for r in rows]
    # strip trailing blank space for cleanliness
    grid = [r.rstrip() for r in grid]
    H = len(grid)
    W = max(len(r) for r in grid)
    grid = [r.ljust(W) for r in grid]
    return grid

def main():
    path = sys.argv[1]
    grid = parse(path)
    H = len(grid)
    W = max(len(r) for r in grid)

    # find 2-letter portal labels: uppercase letter pairs adjacent horizontally/vertically,
    # where both cells are uppercase letters and at least one neighbor is '.'
    labels = {}  # (c1,c2) -> list of (r,c) entry tiles adjacent to label pair
    seen_pairs = set()
    for r in range(H):
        for c in range(W):
            if grid[r][c].isupper():
                # horizontal pair
                if c+1 < W and grid[r][c+1].isupper():
                    key = (grid[r][c], grid[r][c+1])
                    seen_pairs.add(key)
                    labels.setdefault(key, []).append((r, c, r, c+1))
                # vertical pair
                if r+1 < H and grid[r+1][c].isupper():
                    key = (grid[r][c], grid[r+1][c])
                    seen_pairs.add(key)
                    labels.setdefault(key, []).append((r, c, r+1, c))

    # A portal pair has exactly 2 label instances. Entry tiles: open '.' cells orthogonally
    # adjacent to either instance cell.
    portals = {}  # (r,c) -> (r,c) twin entry
    for key, instances in labels.items():
        if len(instances) != 2:
            # could be more if labels repeat; AoC guarantees exactly 2
            print(f"WARN label {key} has {len(instances)} instances", file=sys.stderr)
        if len(instances) != 2:
            continue
        r1a, c1a, r1b, c1b = instances[0]
        r2a, c2a, r2b, c2b = instances[1]
        cells1 = [(r1a-1,c1a),(r1a+1,c1a),(r1a,c1a-1),(r1a,c1a+1),
                  (r1b-1,c1b),(r1b+1,c1b),(r1b,c1b-1),(r1b,c1b+1)]
        cells2 = [(r2a-1,c2a),(r2a+1,c2a),(r2a,c2a-1),(r2a,c2a+1),
                  (r2b-1,c2b),(r2b+1,c2b),(r2b,c2b-1),(r2b,c2b+1)]
        ent1 = set((r,c) for r,c in cells1 if 0<=r<H and 0<=c<W and grid[r][c]=='.')
        ent2 = set((r,c) for r,c in cells2 if 0<=r<H and 0<=c<W and grid[r][c]=='.')
        # link each entry of instance1 to... all entries of instance2? No:
        # standard: the two label instances each connect to their adjacent open cells;
        # stepping onto any open cell adjacent to label X lets you jump to the other side.
        # Simplest robust model: BFS where stepping from an entry of label1 to entry of label2 costs 1.
        # Build: for each entry cell, list of twin entry cells (all pairs across instances).
        for e1 in ent1:
            for e2 in ent2:
                portals.setdefault(e1, set()).add(e2)
                portals.setdefault(e2, set()).add(e1)

    # find AA and ZZ open tiles
    start = end = None
    for key in labels:
        pass
    # locate AA / ZZ tiles directly: find open cell orthogonally adjacent to AA pair / ZZ pair
    aa_inst = labels.get(('A','A'), [])
    zz_inst = labels.get(('Z','Z'), [])
    assert len(aa_inst) == 1, f"AA instances: {len(aa_inst)}"
    assert len(zz_inst) == 1, f"ZZ instances: {len(zz_inst)}"
    def entries(inst):
        r1,c1,r2,c2 = inst
        return [(r1-1,c1),(r1+1,c1),(r1,c1-1),(r1,c1+1),(r2-1,c2),(r2+1,c2),(r2,c2-1),(r2,c2+1)]
    def pick_open(inst):
        for r,c in entries(inst):
            if 0<=r<H and 0<=c<W and grid[r][c]=='.':
                return (r,c)
        raise RuntimeError("no open entry")
    start = pick_open(aa_inst[0])
    end = pick_open(zz_inst[0])

    # BFS
    dist = {start: 0}
    q = deque([start])
    while q:
        r,c = q.popleft()
        d = dist[(r,c)]
        # walk neighbors
        for nr,nc in ((r-1,c),(r+1,c),(r,c-1),(r,c+1)):
            if 0<=nr<H and 0<=nc<W and grid[nr][nc]=='.' and (nr,nc) not in dist:
                dist[(nr,nc)] = d+1
                q.append((nr,nc))
        # portals
        if (r,c) in portals:
            for twin in portals[(r,c)]:
                if twin not in dist:
                    dist[twin] = d+1
                    q.append(twin)

    print("P1:", dist.get(end))

if __name__ == '__main__':
    main()