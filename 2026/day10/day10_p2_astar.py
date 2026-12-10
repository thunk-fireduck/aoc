"""Day10 P2 A* solver.

Key facts:
- Every region has #robots == #shelters, and robots can never share a cell
  (injective simultaneous shift), so the GOAL STATE IS UNIQUE: the shelter set.
- h(state) = max( max_r dist(r, nearest shelter), ceil(sum_r dist(r,S) / 4) )
  Both terms admissible: each broadcast moves each robot <=1 step, so the sum of
  remaining distances drops by <=4 per broadcast; and each robot needs >= its
  individual distance in broadcasts.
- Semantics question: if robot A's target cell is occupied by blocked robot B,
  does A merge into B (overlap-allowed) or stay (no-overlap)? Probe counts merges.
"""
import sys, heapq, time
from collections import deque
import day10_p1 as p1


def parse(grid):
    H = len(grid); W = max(len(r) for r in grid)
    g = [r.ljust(W, "#") for r in grid]
    robots, shelters = set(), set()
    for y, row in enumerate(g):
        for x, c in enumerate(row):
            if c == "@":
                robots.add((y, x))
            elif c == "S":
                shelters.add((y, x))
    return g, H, W, robots, shelters


def individual_dists(g, H, W, robots, shelters):
    """BFS distance from each robot to nearest shelter (free movement)."""
    passable = [[g[y][x] != "#" for x in range(W)] for y in range(H)]
    # multi-source BFS from all shelters
    dist = {}
    dq = deque()
    for s in shelters:
        dist[s] = 0
        dq.append(s)
    while dq:
        (y, x) = dq.popleft()
        d = dist[(y, x)]
        for ny, nx in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
            if 0 <= ny < H and 0 <= nx < W and passable[ny][nx] and (ny,nx) not in dist:
                dist[(ny,nx)] = d + 1
                dq.append((ny,nx))
    return dist


def solve_region(grid, mode="overlap", cap=40_000_000, verbose=True):
    g, H, W, robots, shelters = parse(grid)
    idist = individual_dists(g, H, W, robots, shelters)
    dirs = ((-1, 0, "U"), (1, 0, "D"), (0, 1, "R"), (0, -1, "L"))

    def encode(state):
        # tuple of sorted packed positions; arbitrary precision, no overflow
        return tuple(sorted(y * W + x for (y, x) in state))

    def decode(v):
        return frozenset((p // W, p % W) for p in v)

    def apply(state, dy, dx):
        if mode == "overlap":
            return frozenset(
                (y + dy, x + dx) if (0 <= y + dy < H and 0 <= x + dx < W
                                     and g[y + dy][x + dx] != "#") else (y, x)
                for (y, x) in state)
        # no-overlap: simultaneous shift, but a robot may not move INTO a cell
        # whose occupant stays (and walls block). Two-pass resolution:
        moved = {}
        stays = set()
        targets = {}
        for (y, x) in state:
            ny, nx = y + dy, x + dx
            if 0 <= ny < H and 0 <= nx < W and g[ny][nx] != "#":
                targets[(y, x)] = (ny, nx)
            else:
                stays.add((y, x))
        # a robot may move into target t if t is unoccupied, or occupied by a
        # robot that itself moves away this step
        occ_moving_to = {}
        for src, dst in targets.items():
            occ_moving_to.setdefault(dst, []).append(src)
        result = set()
        for (y, x) in stays:
            result.add((y, x))
        for src, dst in targets.items():
            # dst occupied by a stayer? then src is blocked
            if dst in stays:
                result.add(src)
            else:
                result.add(dst)
        ns = frozenset(result)
        if len(ns) != len(state):
            raise AssertionError("no-overlap mode lost robots")
        return ns

    # heuristic
    rlist = sorted(robots)
    sums = 0
    maxd = 0
    for r in rlist:
        d = idist.get(r)
        if d is None:
            raise AssertionError("robot unreachable from shelters")
        sums += d
        maxd = max(maxd, d)
    h0 = max(maxd, -(-sums // len(robots)))
    if verbose:
        print(f"  heuristic h0={h0} (maxd={maxd}, ceil(sum/n)={-(-sums//len(robots))})")

    start = frozenset(robots)
    goal = frozenset(shelters)
    assert len(goal) == len(robots)
    t0 = time.time()
    open_heap = [(h0, 0, encode(start))]
    g_score = {encode(start): 0}
    closed = set()
    expansions = 0
    while open_heap:
        f, gcost, v = heapq.heappop(open_heap)
        if v in closed:
            continue
        closed.add(v)
        expansions += 1
        state = decode(v)
        if state == goal:
            # reconstruct path? we only need the length; BFS-by-g with consistent h
            return gcost, expansions, time.time() - t0, merges_seen[0]
        for dy, dx, _ in dirs:
            ns = apply(state, dy, dx)
            nv = encode(ns)
            if nv in closed:
                continue
            ng = gcost + 1
            if ng < g_score.get(nv, 1 << 60):
                g_score[nv] = ng
                h = max(
                    max(idist.get(p, 0) for p in ns),
                    -(-sum(idist.get(p, 0) for p in ns) // len(robots)),
                )
                heapq.heappush(open_heap, (ng + h, ng, nv))
        if expansions % 500000 == 0 and verbose:
            print(f"    expansions={expansions} open={len(open_heap)} t={time.time()-t0:.1f}s")
    return None, expansions, time.time() - t0, 0


merges_seen = [0]

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else "day10_input.txt"
    mode = sys.argv[2] if len(sys.argv) > 2 else "overlap"
    regions = p1.parse_regions(path)
    prod = 1
    for k, grid in enumerate(regions):
        n_at = sum(1 for row in grid for c in row if c == "@")
        print(f"region {k}: robots={n_at} mode={mode}")
        res = solve_region(grid, mode=mode)
        if res[0] is None:
            print("  NO SOLUTION")
            sys.exit(1)
        print(f"  min_broadcast={res[0]} expansions={res[1]} time={res[2]:.1f}s")
        prod *= res[0]
    print("PRODUCT:", prod)