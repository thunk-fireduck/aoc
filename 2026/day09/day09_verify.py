"""Independent post-search verifier for AoC 2026 Day 9 P2.

Checks a candidate solved grid WITHOUT using the solver's logic:
1. every non-wall cell is a trace char (no '.' left)
2. every trace cell has exactly degree 2 in the implied edge graph
   (edges = mutual-permission adjacency)
3. the trace graph is exactly ONE connected component (single giant loop)
4. no two adjacent trace cells share >1 edge direction (degree check covers this)
5. recompute the print-time total from BASE costs * position factor and compare.
"""
import sys
from day09_p2 import BASE, CONN, OPP, DIRS


def verify(grid, expected_total=None):
    H, W = len(grid), len(grid[0])
    problems = []
    # 1. no dots
    for r in range(H):
        for c in range(W):
            if grid[r][c] == '.':
                problems.append(f'dot remains at ({r},{c})')
    # 2. degree check + build adjacency
    adj = {}
    for r in range(H):
        for c in range(W):
            ch = grid[r][c]
            if ch == '#':
                continue
            if ch not in BASE:
                problems.append(f'unknown char {ch!r} at ({r},{c})')
                continue
            deg = 0
            for d, (dr, dc) in DIRS.items():
                nr, nc = r + dr, c + dc
                if not (0 <= nr < H and 0 <= nc < W):
                    continue
                nch = grid[nr][nc]
                if nch == '#':
                    continue
                if nch == '.':
                    continue  # caught by check 1
                # edge exists iff both sides permit it
                if d in CONN[ch] and OPP[d] in CONN[nch]:
                    deg += 1
            adj[(r, c)] = deg
            if deg != 2:
                problems.append(f'cell ({r},{c}) has degree {deg}, not 2')
    # 3. connectivity
    if adj:
        start = next(iter(adj))
        seen = {start}
        stack = [start]
        while stack:
            rc = stack.pop()
            r, c = rc
            ch = grid[r][c]
            for d, (dr, dc) in DIRS.items():
                nr, nc = r + dr, c + dc
                if (nr, nc) in seen or (nr, nc) not in adj:
                    continue
                if d in CONN[ch] and OPP[d] in CONN[grid[nr][nc]]:
                    seen.add((nr, nc))
                    stack.append((nr, nc))
        if len(seen) != len(adj):
            problems.append(f'trace graph disconnected: {len(seen)}/{len(adj)} in one component')
    # 5. total
    total = sum(BASE[grid[r][c]] * (1 + r + 1000 * c)
                for r in range(H) for c in range(W) if grid[r][c] in BASE)
    if expected_total is not None and total != expected_total:
        problems.append(f'total {total} != expected {expected_total}')
    return problems, total


if __name__ == '__main__':
    import day09_p2
    ex1 = ['F-7#F7', 'L.....', 'F..JF.', 'L..7..', 'F.....', 'L-J#LJ']
    r1 = day09_p2.solve_p2(ex1)
    probs, total = verify([list(row) for row in r1[1]], 662985)
    print('ex1:', 'VERIFY OK' if not probs else probs)

    ex2 = ['..........', '.|.F..|...', '..|....-..', '...L.F-..J', 'L...#...-.', '.....-...|',
           '..7#L..|..', '|.........', '..||..-.-.', '..........']
    r2 = day09_p2.solve_p2(ex2)
    probs, total = verify([list(row) for row in r2[1]], 2663193)
    print('ex2:', 'VERIFY OK' if not probs else probs)

    # real input
    grid = [l.rstrip('\n') for l in open('d9_input.txt') if l.strip()]
    rr = day09_p2.solve_p2(grid)
    if rr is None:
        print('real: NO SOLUTION')
    else:
        probs, total = verify([list(row) for row in rr[1]])
        print('real total:', total, '| verify:', 'OK' if not probs else probs)
