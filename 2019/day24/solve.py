#!/usr/bin/env python3
"""AoC 2019 Day 24 — Planet of Discord (recursive bug cellular automaton).

P1: 2D grid CA on the 5x5 scan. Bug lives iff exactly 1 of its 4 orthogonal
    neighbours is a bug; empty tile becomes infested iff exactly 1 or 2.
    Rating = sum of 2^i over row-major tile indices of the first REPEATING layout.
P2: same CA on infinitely-recursively-folded space. Geometric containment rule:
      - each 5x5 grid at depth d sits inside cell (2,2) of depth d-1
      - stepping OFF an outer edge of depth d collapses 5-to-1 onto the single
        edge-center tile (2+dr, 2+dc) of depth d-1
      - stepping INTO (2,2) fans out to all 5 tiles of the corresponding edge
        of depth d+1
    Sparse set of (depth, r, c); depths expand dynamically, so no level-bound
    clipping is possible.

Verified: P2 model reproduces the statement's worked example character-for-character
(all 11 Depth grids) before submitting the real answer.

Answers: P1 = 32511025, P2 = 1932 (both server-confirmed).
"""
from collections import defaultdict


def neighbors(r, c, depth):
    """Yield (depth, r, c) for each orthogonal neighbour of the tile at (r, c, depth)."""
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = r + dr, c + dc
        if nr == -1:
            yield (depth - 1, 1, 2)      # off an outer edge: 5-to-1 collapse
        elif nr == 5:
            yield (depth - 1, 3, 2)
        elif nc == -1:
            yield (depth - 1, 2, 1)
        elif nc == 5:
            yield (depth - 1, 2, 3)
        elif nr == 2 and nc == 2:
            # stepping into the hole fans out to a whole edge of the level inside
            if r == 1:
                for k in range(5): yield (depth + 1, 0, k)
            elif r == 3:
                for k in range(5): yield (depth + 1, 4, k)
            elif c == 1:
                for k in range(5): yield (depth + 1, k, 0)
            elif c == 3:
                for k in range(5): yield (depth + 1, k, 4)
        else:
            yield (depth, nr, nc)


def step(bugs):
    """One synchronous CA step over a sparse set of (depth, r, c) bug cells."""
    counts = defaultdict(int)
    for d, r, c in bugs:
        for n in neighbors(r, c, d):
            counts[n] += 1
    new = set()
    for cell, n in counts.items():
        if cell in bugs:
            if n == 1:
                new.add(cell)
        elif n in (1, 2):
            new.add(cell)
    return new


def run(initial, minutes):
    """initial: 5 strings of 5 chars. Returns set of (depth, r, c) after `minutes` steps."""
    bugs = {(0, r, c) for r, row in enumerate(initial)
            for c, ch in enumerate(row) if ch == '#' and (r, c) != (2, 2)}
    for _ in range(minutes):
        bugs = step(bugs)
    return bugs


def part1(initial):
    """Biodiversity rating of the first repeating 2D layout.

    NOTE: P1 is a plain 2D CA -- the center cell is an ordinary cell here, NOT a
    recursive hole. Do not reuse neighbors() from P2 for this.
    """
    def step2d(grid):
        n = len(grid)
        out = []
        for y in range(n):
            row = []
            for x in range(n):
                cnt = 0
                for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < n and 0 <= nx < n and grid[ny][nx] == '#':
                        cnt += 1
                if grid[y][x] == '#':
                    row.append('#' if cnt == 1 else '.')
                else:
                    row.append('#' if cnt in (1, 2) else '.')
            out.append(row)
        return out

    def rating(grid):
        bits = [c == '#' for row in grid for c in row]
        return sum(1 << i for i, b in enumerate(bits) if b)

    grid = [[ch for ch in line] for line in initial]
    seen = set()
    cur = ''.join(''.join(r) for r in grid)
    while cur not in seen:
        seen.add(cur)
        grid = step2d(grid)
        cur = ''.join(''.join(r) for r in grid)
    return rating(grid)


def main():
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else 'day24_input.txt'
    initial = open(path).read().strip().split('\n')
    assert len(initial) == 5 and all(len(l) == 5 for l in initial)
    print(f"P1 rating: {part1(initial)}")
    print(f"P2 bugs after 200 minutes: {len(run(initial, 200))}")


if __name__ == '__main__':
    main()