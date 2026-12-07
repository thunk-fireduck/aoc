"""Resolve ONLY the X component; find the degree-of-freedom and the exact break."""
import re, collections
from fractions import Fraction
lines=[l for l in open('day7_input.txt').read().splitlines() if l.strip()]
re_at=re.compile(r'^([A-Z]+) is at (-?\d+),(-?\d+)$')
re_off=re.compile(r'^([A-Z]+) is ([+-]?-?\d+),([+-]?-?\d+) from ([A-Z]+)$')
re_mid=re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')
anchors=collections.defaultdict(set); offs=collections.defaultdict(set); mids=collections.defaultdict(set)
for ln in lines:
    m=re_at.match(ln)
    if m: anchors[m.group(1)].add((int(m.group(2)),int(m.group(3)))); continue
    m=re_off.match(ln)
    if m: offs[m.group(1)].add((int(m.group(2)),int(m.group(3)),m.group(4))); continue
    m=re_mid.match(ln)
    if m: mids[m.group(1)].add((m.group(2),m.group(3))); continue

# Focus on X's component via BFS, collect all nodes, then solve that subsystem.
adj=collections.defaultdict(set)
for name in set(offs)|set(mids):
    for dx,dy,b in offs[name]: adj[name].add(b); adj[b].add(name)
    for a,b in mids[name]: adj[name].add(a); adj[a].add(name); adj[name].add(b); adj[b].add(name)
seen={'X'}; stack=['X']; comp=set()
while stack:
    n=stack.pop()
    if n in comp: continue
    comp.add(n)
    for nb in adj[n]:
        if nb not in comp: stack.append(nb)
anchor_names={n for n,v in anchors.items() if len(v)==1}
anchored_in_comp=comp & anchor_names
print('X-component size:', len(comp), 'anchored nodes in it:', len(anchored_in_comp))

# Solve just this component
known={}; conflicts=[]
def propose(name,val):
    val=(Fraction(val[0]),Fraction(val[1]))
    if name in known:
        if known[name]!=val: conflicts.append((name,str(known[name]),str(val)))
        return False
    known[name]=val; return True
for n in comp:
    for v in anchors.get(n,()):
        if propose(n,v): pass
changed=True; rounds=0
while changed:
    changed=False; rounds+=1
    for name in comp:
        for dx,dy,b in offs.get(name,()):
            if b in known and name not in known:
                bx,by=known[b]
                if propose(name,(bx+dx,by+dy)): changed=True
            if name in known and b not in known:
                nx,ny=known[name]
                if propose(b,(nx-dx,ny-dy)): changed=True
        for a,b in mids.get(name,()):
            ka,kb=a in known,b in known
            if name not in known and ka and kb:
                ax,ay=known[a]; bx,by=known[b]
                if propose(name,((ax+bx)/2,(ay+by)/2)): changed=True
            if ka and name in known and not kb:
                ax,ay=known[a]; nx,ny=known[name]
                if propose(b,(2*nx-ax,2*ny-ay)): changed=True
            if kb and name in known and not ka:
                bx,by=known[b]; nx,ny=known[name]
                if propose(a,(2*nx-bx,2*ny-by)): changed=True
print('rounds:',rounds,'resolved in comp:',len(known),'/',len(comp),'conflicts:',len(conflicts))
print('X in known?', 'X' in known, '->', known.get('X'))
print('RBRW in known?', 'RBRW' in known, '->', known.get('RBRW'))
print('DFKC in known?', 'DFKC' in known)
# Which component nodes stayed unresolved? Are they the "between" endpoints?
unresolved=sorted(comp - set(known))
print('unresolved count:', len(unresolved))
# For each unresolved, how many constraints reference it
cnt=collections.Counter()
for name in comp:
    for _ in offs.get(name,()): cnt[name]+=1
    for _ in mids.get(name,()): cnt[name]+=1
# also count references as base/endpoint
for name in comp:
    pass
# show DFKC/RBRW/GN constraint multiplicity
for probe in ['X','DFKC','RBRW','GN','GRM','CGCSW']:
    print(f'  {probe}: off-subj lines={len(offs.get(probe,()))} mid-subj lines={len(mids.get(probe,()))} at={len(anchors.get(probe,()))}')