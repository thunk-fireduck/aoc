"""Diagnose the constraint graph: connected components, anchoring, and the X=D_fkC identity."""
import re, collections
from fractions import Fraction

lines = [l for l in open('day7_input.txt').read().splitlines() if l.strip()]
re_at  = re.compile(r'^([A-Z]+) is at (-?\d+),(-?\d+)$')
re_off = re.compile(r'^([A-Z]+) is ([+-]?-?\d+),([+-]?-?\d+) from ([A-Z]+)$')
re_mid = re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')

anchors = collections.defaultdict(set)
offs    = collections.defaultdict(set)   # name -> {(dx,dy,base)}
mids    = collections.defaultdict(set)   # name -> {(a,b)}
for ln in lines:
    m = re_at.match(ln)
    if m: anchors[m.group(1)].add((int(m.group(2)), int(m.group(3)))); continue
    m = re_off.match(ln)
    if m: offs[m.group(1)].add((int(m.group(2)), int(m.group(3)), m.group(4))); continue
    m = re_mid.match(ln)
    if m: mids[m.group(1)].add((m.group(2), m.group(3))); continue

# Build undirected graph over all names; edges connect names linked by any constraint.
adj = collections.defaultdict(set)
def link(a, b):
    adj[a].add(b); adj[b].add(a)

allnodes = set()
for name in set(anchors) | set(offs) | set(mids):
    allnodes.add(name)
# offset: subject <-> base
for name in offs:
    for dx,dy,base in offs[name]:
        link(name, base); allnodes.add(base)
# mid: subject <-> a, subject <-> b
for name in mids:
    for a,b in mids[name]:
        link(name, a); link(name, b); link(name, b)
        allnodes.add(a); allnodes.add(b)

# anchor set: names with an 'at' line (and consistent)
anchor_names = {n for n,vs in anchors.items() if len(vs)==1}
print('total nodes:', len(allnodes))
print('anchored (single "at") names:', len(anchor_names))
multi_at = {n:vs for n,vs in anchors.items() if len(vs)>1}
print('names with conflicting "at":', len(multi_at))

# connected components
seen=set(); comps=[]
for n in sorted(allnodes):
    if n in seen: continue
    stack=[n]; comp=set()
    while stack:
        c=stack.pop()
        if c in comp: continue
        comp.add(c); stack.extend(adj[c]-comp)
    seen|=comp; comps.append(comp)
print('connected components:', len(comps), 'sizes:', sorted((len(c) for c in comps), reverse=True)[:10])

# which component is X in? is it anchored?
def comp_of(name):
    for i,c in enumerate(comps):
        if name in c: return i,c
    return None,None
for probe in ['X','DFKC','RBRW','SHOVEL','GRM','GN']:
    i,c = comp_of(probe)
    anch = sorted(c & anchor_names) if c else []
    print(f'{probe}: component #{i} size={len(c) if c else 0} anchored-names-in-comp={anch[:8]}{"..." if len(anch)>8 else ""} (n_anchored={len(anch)})')

# Is DFKC ever an anchor? ever a mid-endpoint?
print('DFKC in anchors?', 'DFKC' in anchor_names)
print('DFKC as subject of any line?', 'DFKC' in set(anchors)|set(offs)|set(mids))
# where does DFKC appear as base?
bases = collections.Counter()
for name in offs:
    for dx,dy,b in offs[name]: bases[b]+=1
print('DFKC used as offset base', bases['DFKC'], 'time(s)')
# who are the subjects offset from DFKC
print('subjects offset from DFKC:', sorted(n for n in offs for dx,dy,b in offs[n] if b=='DFKC'))
# mid-endpoints that are dangling (never subjects)
dangling_ends = collections.Counter()
subj = set(anchors)|set(offs)|set(mids)
for name in mids:
    for a,b in mids[name]:
        for e in (a,b):
            if e not in subj: dangling_ends[e]+=1
print('dangling mid-endpoints (referenced but never a subject):', len(dangling_ends))
print('  RBRW dangling-mid-endpoint count:', dangling_ends.get('RBRW',0))
print('  GRM is a subject?', 'GRM' in subj, ' GRM dangling-end?', dangling_ends.get('GRM',0))