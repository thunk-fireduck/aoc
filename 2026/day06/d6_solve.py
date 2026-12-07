import re
from collections import Counter

adj = {}
lines = open('aoc2026/input_day6.txt').read().strip().splitlines()
for ln in lines:
    src, dsts = ln.split('-')
    s = int(src)
    ds = [int(x) for x in dsts.split(',')]
    adj.setdefault(s, set()).update(ds)
    for d in ds:
        adj.setdefault(d, set()).add(s)

ids = sorted(adj)
n = len(ids)
print("lines:", len(lines), "nodes:", n, "min id:", ids[0], "max id:", ids[-1])
print("contiguous 1..n:", ids == list(range(1, n + 1)))
deg = Counter(len(v) for v in adj.values())
print("degree histogram:", dict(sorted(deg.items())))
# symmetry check: edge counts consistent
edges = sum(len(v) for v in adj.values()) // 2
print("edges:", edges)
# grid check: n should be k*k
import math
k = math.isqrt(n)
print("sqrt(n):", k, "n==k*k:", n == k * k)

if n == k * k:
    corners = [i for i in ids if len(adj[i]) == 2]
    print("degree-2 nodes (corners):", corners)
    if len(corners) == 4:
        # BFS distances from each corner
        from collections import deque
        def bfs(src):
            dist = {src: 0}
            q = deque([src])
            while q:
                u = q.popleft()
                for v in adj[u]:
                    if v not in dist:
                        dist[v] = dist[u] + 1
                        q.append(v)
            return dist
        d = [bfs(c) for c in corners]
        # coordinates: pick corner order (0,0),(0,k-1),(k-1,0),(k-1,k-1) not needed;
        # use two corners sharing an edge direction. For any two corners a,b:
        # if b is adjacent-corner (same row or col edge), then r = (da+db-(k-1))/2 style.
        # Simpler: coordinates via x = (d0 - d1 + k-1)/2 mapping needs orientation.
        # Generic: for node u, define r+d1 = d0+k-1 or similar; test all consistent assignments.
        c0, c1, c2, c3 = corners
        # assume c0=(0,0), c1=(0,k-1) [top edge], c2=(k-1,0) [left edge]
        # then for node u: d0=r+c, d1=r+(k-1-c), d2=(k-1-r)+c
        # r = (d0+d1-(k-1))/2? d0+d1 = 2r + k-1 -> r=(d0+d1-(k-1))/2. c=(d0+d2-(k-1))/2.
        ok = True
        coords = {}
        for u in ids:
            r = (d[0][u] + d[1][u] - (k - 1)) // 2
            c = (d[0][u] + d[2][u] - (k - 1)) // 2
            coords[u] = (r, c)
        # verify coords are a bijection onto k x k grid
        pts = set(coords.values())
        print("coords bijective onto grid:", pts == {(r, c) for r in range(k) for c in range(k)})
        center = coords[( (k-1)//2, (k-1)//2 )] if k % 2 == 1 else None
        print("k odd:", k % 2 == 1)
        if center:
            print("CENTER ID:", center[0])
            # sanity: adjacency of center should be 4 (interior)
            print("center degree:", len(adj[center[0]]))