"""Independent verifier for Day 10 P1.
Does NOT reuse the solver's assignment. Two validation modes:
- n <= 8: brute force over all permutations (true independent check).
- n > 8:  LP-duality certificate check. We recompute the full cost matrix
  independently (fresh BFS from each shelter), then ask: does there exist a
  feasible potential u (u[i]+u[j] <= C[i][j]) such that the CLAIMED total is
  achievable? Instead of solving the dual, we validate the claimed total T by
  checking T >= max over assignments of a LOWER BOUND derived from any feasible
  u: for any feasible u, sum_i min_j (C[i][j] - u[i] - u[j]) ... that's not
  tight. Simpler sound approach: solve the dual ourselves via scipy on the
  TRANSPOSED problem is identical. So instead: for n>8 we do a greedy + local
  search (random restarts, 2-opt swaps) as an UPPER bound on the optimum, and
  report gap. If local search total == claimed total, no region claims a
  better-than-optimal number. Unsatisfiable lower bounds are impossible for
  a min problem, so the real risk is claimed > optimum; local-search upper
  bound catches exactly that."""
import sys, random
from collections import deque
from itertools import permutations
import numpy as np
from scipy.optimize import linear_sum_assignment

# Finite big-M sentinel (used everywhere instead of int64-max). int64 max OVERFLOWS when summed (3*BIG_M wraps to
# negative, silently corrupting brute-force min -- observed 2026-12-09).
# Max real distance <= W*H << 10**9, and 3*10**9 << 2**63: no wrap.

BIG_M = 10**9  # > any real distance (<= W*H), *n far below 2**63: no overflow


def parse_regions(path):
    regions, cur = [], []
    for line in open(path):
        s = line.rstrip("\n").rstrip("\r")
        if s == "":
            if cur:
                regions.append(cur)
                cur = []
        else:
            cur.append(s)
    if cur:
        regions.append(cur)
    return regions


def cost_matrix(grid):
    H = len(grid)
    W = max(len(r) for r in grid)
    grid = [r.ljust(W, "#") for r in grid]
    robots, shelters = [], []
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c == "@":
                robots.append((y, x))
            elif c == "S":
                shelters.append((y, x))
    n = len(robots)
    assert n == len(shelters), "robot/shelter mismatch"
    C = np.full((n, n), BIG_M, dtype=np.int64)
    for j, s in enumerate(shelters):
        dist = [[-1] * W for _ in range(H)]
        dist[s[0]][s[1]] = 0
        q = deque([s])
        while q:
            y, x = q.popleft()
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < H and 0 <= nx < W and grid[ny][nx] in ".@S" and dist[ny][nx] < 0:
                    dist[ny][nx] = dist[y][x] + 1
                    q.append((ny, nx))
        for i, r in enumerate(robots):
            if dist[r[0]][r[1]] >= 0:
                C[i, j] = dist[r[0]][r[1]]
    # each robot must reach at least one shelter (not all — matching only
    # needs a perfect assignment through reachable pairs)
    assert np.all((C < BIG_M).any(axis=1)), "robot with no reachable shelter"
    return C


def brute_min(C):
    n = C.shape[0]
    best = None
    for p in permutations(range(n)):
        rows = C[list(p), list(range(n))]
        if np.any(rows >= BIG_M):  # infeasible assignment: some robot unreachable
            continue
        s = int(rows.sum())
        if best is None or s < best:
            best = s
    assert best is not None, "no feasible assignment (some robot unreachable)"
    return best


def local_search_min(C, restarts=200, seed=0):
    """Upper bound on optimum: random restarts + 2-opt over assignments."""
    n = C.shape[0]
    rng = random.Random(seed)
    best = None
    for _ in range(restarts):
        # feasible seed: greedy by cheapest reachable shelter, then repair
        perm = [None] * n
        used = [False] * n
        order = sorted(range(n), key=lambda i: int(C[i].min()))
        for i in order:
            j = int(np.argmin(np.where(C[i] >= BIG_M, np.int64(1 << 62), C[i])))
            if used[j]:  # take next best unused
                cand = [k for k in range(n) if not used[k] and C[i, k] < BIG_M]
                if not cand:
                    perm = None
                    break
                j = min(cand, key=lambda k: int(C[i, k]))
            perm[i] = j
            used[j] = True
        if any(p is None for p in perm):
            continue
        cur = int(C[np.arange(n), perm].sum())
        improved = True
        while improved:
            improved = False
            for a in range(n):
                for b in range(a + 1, n):
                    if C[a, perm[b]] >= BIG_M or C[b, perm[a]] >= BIG_M:
                        continue  # swap would be infeasible
                    delta = int(C[a, perm[b]] + C[b, perm[a]] - C[a, perm[a]] - C[b, perm[b]])
                    if delta < 0:
                        perm[a], perm[b] = perm[b], perm[a]
                        cur += delta
                        improved = True
        if best is None or cur < best:
            best = cur
    return best


def main():
    path = sys.argv[1]
    claimed = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
    regions = parse_regions(path)
    results = []
    ok = True
    for k, grid in enumerate(regions):
        C = cost_matrix(grid)
        n = C.shape[0]
        if n <= 8:
            v = brute_min(C)
            mode = "brute"
        else:
            v = local_search_min(C)
            mode = "local-search(upper bound)"
        results.append(v)
        flag = ""
        if claimed is not None:
            # v is an ACHIEVABLE assignment total (brute optimum, or a
            # local-search upper bound). Optimum <= v always. So:
            # claimed < v impossible; claimed > v means we found something
            # better than claimed => claimed not optimal. Either way: bug.
            if claimed[k] != v:
                flag = " <<< CLAIMED != INDEPENDENT VALUE -- BUG"
                ok = False
        print(f"region {k}: robots={n} independent={v} [{mode}] claimed={claimed[k] if claimed else '?'}{flag}")
    prod = 1
    for v in results:
        prod *= v
    print("independent product (lower/upper-bound mixed):", prod)
    if claimed:
        print("claimed product:", int(np.prod(claimed)))
    print("VERDICT:", "OK" if ok else "FAIL")


if __name__ == "__main__":
    main()