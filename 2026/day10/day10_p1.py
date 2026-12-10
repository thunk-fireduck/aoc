"""Day 10 P1: Icy Expanse. Per region, min total moves to place all robots
on distinct shelters. Min-cost perfect matching (robots x shelters) on BFS
distances through passable tiles (., @, S). # = wall (impassable)."""
import sys
from collections import deque
import numpy as np
from scipy.optimize import linear_sum_assignment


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


def region_solve(grid):
    H = len(grid)
    W = max(len(r) for r in grid)
    g = [r.ljust(W, "#") for r in grid]
    robots, shelters = [], []
    for y, row in enumerate(g):
        for x, c in enumerate(row):
            if c == "@":
                robots.append((y, x))
            elif c == "S":
                shelters.append((y, x))
    assert len(robots) == len(shelters), (len(robots), len(shelters))
    n = len(robots)

    def bfs(src):
        dist = [[-1] * W for _ in range(H)]
        dist[src[0]][src[1]] = 0
        q = deque([src])
        while q:
            y, x = q.popleft()
            d = dist[y][x]
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                ny, nx = y + dy, x + dx
                if 0 <= ny < H and 0 <= nx < W and g[ny][nx] != "#" and dist[ny][nx] < 0:
                    dist[ny][nx] = d + 1
                    q.append((ny, nx))
        return dist

    # cost matrix: robot i -> shelter j
    C = np.full((n, n), np.iinfo(np.int64).max, dtype=np.int64)
    for j, s in enumerate(shelters):
        d = bfs(s)
        for i, r in enumerate(robots):
            if d[r[0]][r[1]] >= 0:
                C[i, j] = d[r[0]][r[1]]
    ri, ci = linear_sum_assignment(C)
    total = int(C[ri, ci].sum())
    return total, n


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "aoc2026/day10_input.txt"
    regions = parse_regions(path)
    print("regions:", len(regions))
    prod = 1
    for k, grid in enumerate(regions):
        total, n = region_solve(grid)
        print(f"region {k}: robots={n} min_moves={total}")
        prod *= total
    print("PRODUCT:", prod)


if __name__ == "__main__":
    main()