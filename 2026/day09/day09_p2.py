#!/usr/bin/env python3
"""AoC 2026 Day 9 Part 2: single closed loop.

Every '.' must resolve to a shape (a pair of directions) so that ALL trace cells
form exactly one closed loop. Search = backtracking with:
  - candidate sets per dot cell (pairs of directions, both in-bounds/non-# and
    reciprocating if the neighbor is a known shape)
  - unit propagation during search: any dot whose cand set collapses to 1 is
    force-assigned, pruning its dot neighbors (which may cascade)
  - MRV branching, full rollback on failure
  - leaf check: union-find says all trace cells are one component
Seeded by the P1 fixpoint (day09.solve) which resolves most dots already.
"""
import sys
import day09

BASE = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
CONN = {'|': ('N', 'S'), '-': ('W', 'E'), 'F': ('S', 'E'),
        '7': ('S', 'W'), 'L': ('N', 'E'), 'J': ('N', 'W')}
DIRS = {'N': (-1, 0), 'S': (1, 0), 'W': (0, -1), 'E': (0, 1)}
OPP = {'N': 'S', 'S': 'N', 'W': 'E', 'E': 'W'}
PAIR2SHAPE = {frozenset(ds): s for s, ds in CONN.items()}
DL = ('N', 'S', 'W', 'E')


def solve_p2(grid, verbose=False):
    t1, known = day09.solve(grid)
    H, W = len(grid), len(grid[0])
    # candidate pairs per dot cell
    cand = {}
    for r in range(H):
        for c in range(W):
            if known[r][c] == '.':
                ok = set()
                for i in range(4):
                    for j in range(i + 1, 4):
                        d1, d2 = DL[i], DL[j]
                        good = True
                        for d in (d1, d2):
                            dr, dc = DIRS[d]
                            nr, nc = r + dr, c + dc
                            if not (0 <= nr < H and 0 <= nc < W):
                                good = False
                                break
                            nch = known[nr][nc]
                            if nch == '#':
                                good = False
                                break
                            if nch != '.' and OPP[d] not in CONN[nch]:
                                good = False
                                break
                        if good:
                            ok.add(frozenset((d1, d2)))
                # FORCE: a fixed neighbor with an edge pointing AT this dot
                # obligates the dot to reciprocate (mutual edges in a closed loop)
                forced = set()
                for d in DL:
                    dr, dc = DIRS[d]
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < H and 0 <= nc < W:
                        nch = known[nr][nc]
                        if nch in BASE and OPP[d] in CONN[nch]:
                            forced.add(d)
                if forced:
                    ok = {p for p in ok if forced <= p}
                cand[(r, c)] = ok
                if not ok:
                    return None
    dots = list(cand)

    # union-find with rollback
    uf = {}
    uf_undo = []
    size = {}
    size_undo = []
    target = sum(1 for r in range(H) for c in range(W) if known[r][c] != '.' and known[r][c] != '#')
    for r in range(H):
        for c in range(W):
            if known[r][c] != '.':
                uf[(r, c)] = (r, c)
                size[(r, c)] = 1
    for rc in dots:
        uf[rc] = rc
        size[rc] = 1

    def find(x):
        # NO path compression: rollback must restore uf exactly.
        while uf[x] != x:
            x = uf[x]
        return x

    # pass 1: seed ALL trace cells (dots + fixed) before any union
    for r in range(H):
        for c in range(W):
            ch = known[r][c]
            if ch != '.' and ch in BASE:
                uf[(r, c)] = (r, c)
    # pass 2: union statically-connected fixed pairs, track size
    for r in range(H):
        for c in range(W):
            ch = known[r][c]
            if ch != '.' and ch in BASE:
                for d in CONN[ch]:
                    dr, dc = DIRS[d]
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < H and 0 <= nc < W:
                        nch = known[nr][nc]
                        if nch != '.' and nch in BASE and OPP[d] in CONN[nch]:
                            ra, rb = find((r, c)), find((nr, nc))
                            if ra != rb:
                                uf[ra] = rb
                                uf_undo.append((ra, rb))
                                old_sz = size[rb]
                                size[rb] = size[rb] + size[ra]
                                size_undo.append((rb, old_sz))

    def link(rc):
        """Union rc with trace neighbors via mutual edges.
        Returns False if a cycle closes inside a component smaller than target.
        Size is tracked on the SURVIVING ROOT (rb): uf[ra]=rb makes rb the root,
        so size must accumulate into size[rb], not size[ra]."""
        pair = assign[rc]
        for d in pair:
            dr, dc = DIRS[d]
            nr, nc = rc[0] + dr, rc[1] + dc
            if 0 <= nr < H and 0 <= nc < W:
                nch = known[nr][nc]
                mutual = False
                if (nr, nc) in cand:
                    if (nr, nc) in assign and OPP[d] in assign[(nr, nc)]:
                        mutual = True
                elif nch in BASE and OPP[d] in CONN[nch]:
                    mutual = True
                if mutual:
                    ra, rb = find(rc), find((nr, nc))
                    if ra == rb:
                        if size[rb] < target:
                            return False  # premature closed loop: dead branch
                        continue
                    uf[ra] = rb
                    uf_undo.append((ra, rb))
                    old_sz = size[rb]
                    size[rb] = size[rb] + size[ra]
                    size_undo.append((rb, old_sz))
        return True

    assign = {}
    assign_added = []  # insertion-order log of keys added to assign (for rollback)
    undo_stack = []  # (cell, old_cand_set) for cand mutations
    calls = [0]

    def prune_cell(rc, need):
        """Keep only pairs in cand[rc] containing direction `need`. Record undo.
        Returns True if the set became empty (contradiction) else False."""
        old = cand[rc]
        new = frozenset(p for p in old if need in p)
        if len(new) != len(old):
            undo_stack.append((rc, old))
            cand[rc] = new
        return len(new) == 0

    def propagate():
        """Unit propagation + neighbor pruning until fixpoint.
        Returns False on contradiction."""
        changed = True
        while changed:
            changed = False
            # force-assign any dot with a single candidate
            for rc in dots:
                if rc in assign:
                    continue
                if len(cand[rc]) == 1:
                    pair = next(iter(cand[rc]))
                    if rc not in assign:
                        assign[rc] = pair
                        assign_added.append(rc)
                    changed = True
                    if not link(rc):
                        return False
                    # prune this cell's dot neighbors toward the used directions
                    for d in pair:
                        dr, dc = DIRS[d]
                        nr, nc = rc[0] + dr, rc[1] + dc
                        if 0 <= nr < H and 0 <= nc < W and (nr, nc) in cand:
                            if prune_cell((nr, nc), OPP[d]):
                                return False
            # arc-consistency pass: prune pairs whose direction points at a dot
            # neighbor that has no candidate containing the reciprocal
            for rc in dots:
                if rc in assign:
                    continue
                old = cand[rc]
                if len(old) <= 1:
                    continue
                new = frozenset()
                for pair in old:
                    ok = True
                    for d in pair:
                        dr, dc = DIRS[d]
                        nr, nc = rc[0] + dr, rc[1] + dc
                        if 0 <= nr < H and 0 <= nc < W and (nr, nc) in cand:
                            if not any(OPP[d] in p for p in cand[(nr, nc)]):
                                ok = False
                                break
                    if ok:
                        new = new | {pair}
                if len(new) != len(old):
                    undo_stack.append((rc, old))
                    cand[rc] = new
                    if len(new) == 0:
                        return False
                    changed = True
        return True

    def dfs():
        calls[0] += 1
        mark = len(undo_stack)
        uf_mark = len(uf_undo)
        assign_mark = len(assign_added)
        sz_mark = len(size_undo)
        if not propagate():
            # roll back this frame's mutations
            _rollback(mark, uf_mark, assign_mark, sz_mark)
            return False
        # MRV: unassigned dot with fewest candidates
        best = None
        bestn = 99
        for rc in dots:
            if rc not in assign:
                n = len(cand[rc])
                if n < bestn:
                    bestn, best = n, rc
                    if n == 1:
                        break
        if best is None:
            # complete assignment: every dot must be assigned, then verify single component
            assert all(rc in assign for rc in dots), 'leaf-check: unassigned dots remain'
            allroots = set()
            for r in range(H):
                for c in range(W):
                    ch = known[r][c]
                    if ch != '.' and ch in BASE:
                        allroots.add(find((r, c)))
            # do NOT roll back on success: state must survive to solve_p2.
            # on failure the parent branch's rollback covers this frame.
            return len(allroots) == 1
        r, c = best
        for pair in sorted(cand[(r, c)], key=lambda p: (len(p), sorted(p))):
            assign[(r, c)] = pair
            assign_added.append((r, c))
            ok = True
            for d in pair:
                dr, dc = DIRS[d]
                nr, nc = r + dr, c + dc
                if 0 <= nr < H and 0 <= nc < W:
                    nch = known[nr][nc]
                    if (nr, nc) in cand:
                        if prune_cell((nr, nc), OPP[d]):
                            ok = False
                            break
                        if (nr, nc) in assign and OPP[d] not in assign[(nr, nc)]:
                            ok = False
                            break
            if ok and link((r, c)) and dfs():
                return True
            del assign[(r, c)]
            _rollback(mark, uf_mark, assign_mark, sz_mark)
        return False

    def _rollback(mark, uf_mark, assign_mark, sz_mark):
        # restore assign: remove keys added since this frame
        added = assign_added[assign_mark:]
        del assign_added[assign_mark:]
        for rc in reversed(added):
            assign.pop(rc, None)
        # restore cand sets
        entries = undo_stack[mark:]
        del undo_stack[mark:]
        for rc, old in reversed(entries):
            cand[rc] = old
        # restore uf
        merges = uf_undo[uf_mark:]
        del uf_undo[uf_mark:]
        for ra, rb in reversed(merges):
            uf[ra] = ra
        # restore size
        szs = size_undo[sz_mark:]
        del size_undo[sz_mark:]
        for root, oldsz in reversed(szs):
            size[root] = oldsz

    if not dfs():
        return None
    final = [[known[r][c] if known[r][c] != '.' else PAIR2SHAPE[assign[(r, c)]]
              for c in range(W)] for r in range(H)]
    total = sum(BASE[ch] * (1 + r + 1000 * c)
                for r, row in enumerate(final) for c, ch in enumerate(row) if ch in BASE)
    if verbose:
        print('dfs calls:', calls[0], file=sys.stderr)
    return total, final


def show(g):
    return '\n'.join(''.join(row) for row in g)


if __name__ == '__main__':
    ex1 = ['F-7#F7', 'L.....', 'F..JF.', 'L..7..', 'F.....', 'L-J#LJ']
    r1 = solve_p2(ex1, verbose=True)
    print('ex1 P2:', 'NO SOLUTION' if r1 is None else f'total={r1[0]} expect=662985 {"PASS" if r1[0]==662985 else "FAIL"}')

    ex2 = ['..........', '.|.F..|...', '..|....-..', '...L.F-..J', 'L...#...-.', '.....-...|', '..7#L..|..', '|.........', '..||..-.-.', '..........']
    r2 = solve_p2(ex2, verbose=True)
    print('ex2 P2:', 'NO SOLUTION' if r2 is None else f'total={r2[0]} expect=2663193 {"PASS" if r2[0]==2663193 else "FAIL"}')