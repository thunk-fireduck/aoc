"""Trace the exact constraint path from X to the nearest anchor. Find where propagation breaks."""
import re, collections
from fractions import Fraction

lines = [l for l in open('day7_input.txt').read().splitlines() if l.strip()]
re_at  = re.compile(r'^([A-Z]+) is at (-?\d+),(-?\d+)$')
re_off = re.compile(r'^([A-Z]+) is ([+-]?-?\d+),([+-]?-?\d+) from ([A-Z]+)$')
re_mid = re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')

anchors = collections.defaultdict(set)
offs    = collections.defaultdict(set)
mids    = collections.defaultdict(set)
for ln in lines:
    m = re_at.match(ln)
    if m: anchors[m.group(1)].add((int(m.group(2)), int(m.group(3)))); continue
    m = re_off.match(ln)
    if m: offs[m.group(1)].add((int(m.group(2)), int(m.group(3)), m.group(4))); continue
    m = re_mid.match(ln)
    if m: mids[m.group(1)].add((m.group(2), m.group(3))); continue

anchor_names = {n for n,vs in anchors.items() if len(vs)==1}

# every raw line mentioning a given name (subject OR reference), to see full usage
def mentions(name):
    out=[]
    for i,ln in enumerate(lines,1):
        toks = re.findall(r'[A-Z]+', ln)
        if name in toks: out.append((i,ln))
    return out

for probe in ['X','DFKC','RBRW','GN','GRM']:
    ms = mentions(probe)
    print(f'--- {probe}: {len(ms)} line(s) ---')
    for i,ln in ms[:6]:
        subj = re.match(r'^([A-Z]+)', ln).group(1)
        isanchor = 'ANCHORED' if subj in anchor_names else 'subj-unanchored'
        print(f'  L{i} [{isanchor}]: {ln}')

# BFS from X over undirected adjacency, find nearest anchor, print path
adj = collections.defaultdict(set)
for name in offs:
    for dx,dy,b in offs[name]: adj[name].add(b); adj[b].add(name)
for name in mids:
    for a,b in mids[name]: adj[name].add(a); adj[a].add(name); adj[name].add(b); adj[b].add(name)

# BFS shortest path X -> any anchor
from collections import deque
def bfs_path(start):
    if start in anchor_names: return [start]
    q=deque([(start,[start])]); seen={start}
    while q:
        node,path=q.popleft()
        for nb in adj[node]:
            if nb in seen: continue
            npath=path+[nb]
            if nb in anchor_names: return npath
            seen.add(nb); q.append((nb,npath))
    return None

for probe in ['X','DFKC','RBRW']:
    p = bfs_path(probe)
    print(f'{probe} -> nearest anchor path: {"NOT FOUND (isolated)" if p is None else " -> ".join(p)}')