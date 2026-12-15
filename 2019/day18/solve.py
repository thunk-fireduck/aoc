#!/usr/bin/env python3
"""Advent of Code 2019 Day 18 — Many-Worlds Interpretation / Four Vaults.

Self-contained; no cross-day imports. Usage:
    python3 solve.py <input_file> [1|2]     (default: both parts)

Part 1: single robot, collect all 26 keys. Dijkstra/BFS over (pos, keymask).
        Real input answer: 4246.
Part 2: four robots. The puzzle replaces the middle 3x3 `.../.@./...` with
        `@#@/###/@#@`, making the divider row and column fully solid wall and
        splitting the map into four independent quadrants, each with one
        entrance. Robots are wall-confined; a key unlocks its door globally.
        Each key is collectible only by the robot of its own quadrant, and
        waiting is free (only moves count), so a door in quadrant Q whose key
        letter lives in another quadrant is PRE-OPENED. Total = sum of four
        independent single-robot BFS solves over (pos, quadrant-key-mask).
        Real input answer: 1940 (server-confirmed).

NOTE: A joint-state Dijkstra over (keymask, 4 robot positions) also solves
the examples exactly but explodes on the real 81x81 map. The quadrant
decomposition is exact under the puzzle's guarantee that the replacement
splits the map into four separate sections.
"""
import sys
import heapq
from collections import deque


def _read(path):
    return [l.rstrip('\n') for l in open(path) if l.strip()]


def part1(rows):
    W = max(len(r) for r in rows)
    grid = [list(r.ljust(W, '#')) for r in rows]
    H = len(grid)
    pos_of = {}
    for y, r in enumerate(grid):
        for x, ch in enumerate(r):
            if ch.islower():
                pos_of[ch] = (y, x)
            elif ch == '@':
                pos_of['@'] = (y, x)
    keys = sorted(c for c in pos_of if c != '@')
    kidx = {c: i for i, c in enumerate(keys)}
    NK = len(keys)
    sy, sx = pos_of['@']
    start = sy * W + sx
    pq = [(0, start, 0)]
    visited = set()
    full = (1 << NK) - 1
    while pq:
        d, p, mask = heapq.heappop(pq)
        if (p, mask) in visited:
            continue
        visited.add((p, mask))
        y, x = divmod(p, W)
        ch = grid[y][x]
        if ch.islower():
            mask |= 1 << kidx[ch]
        if mask == full:
            return d
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if not (0 <= ny < H and 0 <= nx < W):
                continue
            c2 = grid[ny][nx]
            if c2 == '#':
                continue
            if c2.isupper():
                # door passable iff we hold the key
                pass  # doors are passable once the mask has the bit; keys are
            # lower: always passable. Uppercase handled below via mask check.
            if c2.isupper() and not ((mask >> kidx[c2.lower()]) & 1):
                # may still gain the key this step? No — key is a separate cell.
                continue
            if (ny * W + nx, mask) not in visited:
                heapq.heappush(pq, (d + 1, ny * W + nx, mask))
    return None


def _replace_center(rows):
    W = max(len(r) for r in rows)
    g = [list(r.ljust(W, '#')) for r in rows]
    H = len(g)
    cy, cx = H // 2, W // 2
    assert g[cy][cx] == '@'
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            g[cy + dy][cx + dx] = '#'
    for dy, dx in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
        g[cy + dy][cx + dx] = '@'
    return [''.join(r) for r in g], H, W


def _quad_solve(grid, H, W, qr0, qr1, qc0, qc1):
    """Min moves for one quadrant's robot to collect all keys inside it.
    Doors whose key letter is OUTSIDE this quadrant are pre-opened."""
    qkeys = sorted(set(grid[y][x] for y in range(qr0, qr1 + 1)
                       for x in range(qc0, qc1 + 1) if grid[y][x].islower()))
    kidx = {ch: i for i, ch in enumerate(qkeys)}
    full = (1 << len(qkeys)) - 1
    if full == 0:
        return 0
    ents = [(y, x) for y in range(qr0, qr1 + 1)
            for x in range(qc0, qc1 + 1) if grid[y][x] == '@']
    assert len(ents) == 1
    y0, x0 = ents[0]
    seen = {(y0, x0, 0)}
    q = deque([(y0, x0, 0, 0)])
    while q:
        y, x, mask, d = q.popleft()
        if mask == full:
            return d
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if not (qr0 <= ny <= qr1 and qc0 <= nx <= qc1):
                continue
            ch = grid[ny][nx]
            if ch == '#':
                continue
            nmask = mask
            if ch.islower():
                nmask |= 1 << kidx[ch]
            elif ch.isupper() and ch.lower() in kidx \
                    and not ((mask >> kidx[ch.lower()]) & 1):
                continue
            if (ny, nx, nmask) not in seen:
                seen.add((ny, nx, nmask))
                q.append((ny, nx, nmask, d + 1))
    return None


def part2(rows, verbose=True):
    grid, H, W = _replace_center(rows)
    cy, cx = H // 2, W // 2
    assert all(ch == '#' for ch in grid[cy]), "divider row not solid"
    assert all(r[cx] == '#' for r in grid), "divider col not solid"
    quads = {
        'TL': (0, cy - 1, 0, cx - 1),
        'TR': (0, cy - 1, cx + 1, W - 1),
        'BL': (cy + 1, H - 1, 0, cx - 1),
        'BR': (cy + 1, H - 1, cx + 1, W - 1),
    }
    total = 0
    for name in ('TL', 'TR', 'BL', 'BR'):
        r = _quad_solve(grid, H, W, *quads[name])
        assert r is not None, f"quadrant {name} unreachable"
        if verbose:
            qr0, qr1, qc0, qc1 = quads[name]
            qk = sorted(set(grid[y][x] for y in range(qr0, qr1 + 1)
                            for x in range(qc0, qc1 + 1) if grid[y][x].islower()))
            print(f"  {name}: {len(qk)} keys -> {r} moves")
        total += r
    return total


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    rows = _read(sys.argv[1])
    which = sys.argv[2] if len(sys.argv) > 2 else 'both'
    if which in ('1', 'both'):
        print(f"P1: {part1(rows)}")
    if which in ('2', 'both'):
        print(f"P2: {part2(rows)}")


if __name__ == '__main__':
    main()