from collections import deque

adj = {}
for ln in open('aoc2026/input_day6.txt').read().strip().splitlines():
    s, ds = ln.split('-')
    s = int(s); ds = [int(x) for x in ds.split(',')]
    adj.setdefault(s, set()).update(ds)
    for d in ds:
        adj.setdefault(d, set()).add(s)

ids = sorted(adj)
n = len(ids)          # 1681
k = 41                # grid side
corners = [i for i in ids if len(adj[i]) == 2]
assert len(corners) == 4 and n == k * k

def bfs(src):
    dist = {src: 0}; q = deque([src])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1; q.append(v)
    return dist

# Corner A=103 at (0,0). If corner B=369 is at (0,k-1) [same top row],
# then r = (dA + dB - (k-1))/2, c = dA - r.
A, B = 103, 369
dA, dB = bfs(A), bfs(B)
coord = {}
for u in ids:
    r = (dA[u] + dB[u] - (k - 1)) // 2
    c = dA[u] - r
    coord[u] = (r, c)

pts = set(coord.values())
assert pts == {(r, c) for r in range(k) for c in range(k)}, "coords not bijective"

# sanity: adjacency implies Manhattan distance 1
for u in ids:
    for v in adj[u]:
        r1, c1 = coord[u]; r2, c2 = coord[v]
        assert abs(r1 - r2) + abs(c1 - c2) == 1, (u, v)

# Isometry: complex map z -> a*z+b (rotation) or a*conj(z)+b (reflection).
def solve(src_pts, tgt_pts):
    # src_pts: list of 3 complex from grid coords; tgt_pts: list of 3 complex targets
    s1, s2, s3 = src_pts; t1, t2, t3 = tgt_pts
    a_rot = (t2 - t1) / (s2 - s1)
    assert abs(abs(a_rot) - 1) < 1e-9
    b_rot = t1 - a_rot * s1
    if abs(a_rot * s3 + b_rot - t3) < 1e-9:
        return a_rot, b_rot, 'rotation'
    a_ref = (t2 - t1) / ((s2 - s1).conjugate())
    assert abs(abs(a_ref) - 1) < 1e-9
    b_ref = t1 - a_ref * s2.conjugate()
    if abs(a_ref * s3.conjugate() + b_ref - t3) < 1e-9:
        return a_ref, b_ref, 'reflection'
    raise ValueError('no isometry fits')

def z(r, c):
    return complex(c, r)  # x=col, y=row mapping choice; consistent throughout

src = [z(*coord[i]) for i in (1, 2, 3)]
tgt = [z(30, 47), z(59, 29), z(35, 56)]  # light1=(47,30) light2=(29,59) light3=(56,35)
a, b, kind = solve(src, tgt)
print("transform kind:", kind)

# verify all three anchors map correctly
for s, t in zip(src, tgt):
    m = a * s + b if kind == 'rotation' else a * s.conjugate() + b
    assert abs(m - t) < 1e-9

w = coord[2026]
m = a * z(*w) + b if kind == 'rotation' else a * z(*w).conjugate() + b
print("light 2026 grid coords (r,c):", w)
print("light 2026 target (x,y):", (round(m.real), round(m.imag)))
# also report under swapped axis convention for the receipt
m2 = a * complex(w[1], w[0]) + b if kind == 'rotation' else a * complex(w[1], w[0]).conjugate() + b
print("light 2026 alt convention (x,y):", (round(m2.real), round(m2.imag)))