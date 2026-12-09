#!/usr/bin/env python3
"""AoC 2026 Day 9: Peaceful Parlor.
Rule: a '.' candidate shape s at (r,c) is valid iff every connection direction d
of s points at an in-bounds tile that is not '#' and, if that tile is a KNOWN
shape, has the OPP[d] connection (mutual reciprocity). '.' neighbors adapt later.
Fixpoint until no candidate sets shrink. P1 = sum base*position_factor over known.
"""
import sys

BASE = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
CONN = {'|': ('N', 'S'), '-': ('W', 'E'), 'F': ('S', 'E'),
        '7': ('S', 'W'), 'L': ('N', 'E'), 'J': ('N', 'W')}
DIRS = {'N': (-1, 0), 'S': (1, 0), 'W': (0, -1), 'E': (0, 1)}
OPP = {'N': 'S', 'S': 'N', 'W': 'E', 'E': 'W'}


def solve(grid):
    H, W = len(grid), len(grid[0])
    assert all(len(row) == W for row in grid), 'ragged grid'
    known = [list(row) for row in grid]
    cand = [[set(CONN) if grid[r][c] == '.' else None for c in range(W)] for r in range(H)]

    def valid(r, c, s):
        # rule 1: every connection I declare points at an in-bounds, non-# tile
        # that reciprocates if known.
        for d in CONN[s]:
            dr, dc = DIRS[d]
            nr, nc = r + dr, c + dc
            if not (0 <= nr < H and 0 <= nc < W):
                return False
            if known[nr][nc] == '#':
                return False
            if known[nr][nc] != '.' and OPP[d] not in CONN[known[nr][nc]]:
                return False  # dangling edge into a known shape that doesn't reciprocate
        # rule 2: every KNOWN neighbor that connects toward me imposes that
        # direction on me -- my candidate must include it.
        for d in CONN[s]:
            pass
        for d in ('N', 'S', 'W', 'E'):
            dr, dc = DIRS[d]
            nr, nc = r + dr, c + dc
            if 0 <= nr < H and 0 <= nc < W and known[nr][nc] not in ('.', '#'):
                if OPP[d] in CONN[known[nr][nc]]:
                    # neighbor connects toward me from direction d; I must accept it
                    if d not in CONN[s]:
                        return False
        return True

    changed = True
    while changed:
        changed = False
        for r in range(H):
            for c in range(W):
                if known[r][c] == '.' and cand[r][c] is not None and len(cand[r][c]) > 1:
                    keep = {s for s in cand[r][c] if valid(r, c, s)}
                    if len(keep) < len(cand[r][c]):
                        cand[r][c] = keep
                        changed = True
                        if len(keep) == 1:
                            known[r][c] = keep.pop()
    total = 0
    for r in range(H):
        for c in range(W):
            s = known[r][c]
            if s in BASE:
                total += BASE[s] * (1 + r + 1000 * c)
    return total, known


def show(known):
    return '\n'.join(''.join(row) for row in known)


if __name__ == '__main__':
    ex1 = ["...#..", "......", "F...F.", "L..7..", "......", "...#.."]
    ex1_final = ["F-7#F7", "L.....", "F..JF.", "L..7..", "F.....", "L-J#LJ"]
    t, k = solve(ex1)
    ded = show(k).split('\n')
    ok = t == 290521
    print('ex1 total:', t, '(expect 290521)', 'PASS' if ok else 'FAIL')
    if ded != ex1_final:
        print('ex1 grid differs from puzzle final:')
        print(show(k))
    ex2 = ["..........", ".|.F..|...", "..|....-..", "...L.F-..J", "L...#...-.",
           ".....-...|", "..7#L..|..", "|.........", "..||..-.-.", ".........."]
    ex2_final = ["F7F-.....7", "|||F..|L..", "..||FJL-..", "...LJF-..J", "L..7#L..-7",
                 "F..JF-.F7|", "|F7#L..|||", "|||F...JLJ", "||||..---7", "LJLJL----J"]
    t2, k2 = solve(ex2)
    print('ex2 total:', t2, '(expect 1853455)', 'PASS' if t2 == 1853455 else 'FAIL')
    ded2 = show(k2).split('\n')
    if ded2 != ex2_final:
        print('ex2 grid differs from puzzle final:')
        print(show(k2))
    if len(sys.argv) > 1:
        grid = open(sys.argv[1]).read().splitlines()
        grid = [row.rstrip('\r') for row in grid if row != '']
        tp, kp = solve(grid)
        print('real input P1 total:', tp)
        open('day09_deduced.txt', 'w').write(show(kp) + '\n')
