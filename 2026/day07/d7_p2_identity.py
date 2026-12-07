"""Day 7 P2 solver: solve for X using the giant-X identity."""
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

# giant-X identity: treat X and RBRW as literally the same location
anchors['X'] |= anchors.get('RBRW', set())
anchors['RBRW'] |= anchors.get('X', set())
offs['X'] |= offs.get('RBRW', set())
offs['RBRW'] |= offs.get('X', set())
mids['X'] |= mids.get('RBRW', set())
mids['RBRW'] |= mids.get('X', set())

known = {}
conflicts = []
def propose(name, val, why):
    val = (Fraction(val[0]), Fraction(val[1]))
    if name in known:
        if known[name] != val:
            conflicts.append((name, str(known[name]), str(val), why))
        return False
    known[name] = val
    return True

changed = True; rounds = 0
while changed:
    changed = False; rounds += 1
    for name, vs in anchors.items():
        if len(vs) > 1:
            conflicts.append(('AT-CONFLICT', name, sorted(vs), 'multiple at'))
        for v in vs:
            if propose(name, v, 'at'): changed = True
    for name in list(offs):
        for dx, dy, base in offs[name]:
            if base in known and name not in known:
                bx, by = known[base]
                if propose(name, (bx+dx, by+dy), f'off from {base}'): changed = True
            if name in known and base not in known:
                nx, ny = known[name]
                if propose(base, (nx-dx, ny-dy), f'inv-off from {name}'): changed = True
    for name in list(mids):
        for a, b in mids[name]:
            ka, kb = a in known, b in known
            if name not in known and ka and kb:
                ax, ay = known[a]; bx, by = known[b]
                if propose(name, ((ax+bx)/2, (ay+by)/2), f'mid {a},{b}'): changed = True
            if ka and name in known and not kb:
                ax, ay = known[a]; nx, ny = known[name]
                if propose(b, (2*nx-ax, 2*ny-ay), f'inv-mid'): changed = True
            if kb and name in known and not ka:
                bx, by = known[b]; nx, ny = known[name]
                if propose(a, (2*nx-bx, 2*ny-by), f'inv-mid'): changed = True

print('rounds:', rounds, 'known:', len(known), 'conflicts:', len(conflicts))
for c in conflicts[:10]: print('  CONFLICT:', c)
all_subjects = set(anchors) | set(offs) | set(mids)
unk = sorted(all_subjects - set(known))
print('subjects:', len(all_subjects), 'unknown:', len(unk))
print('X =', known.get('X', 'UNKNOWN'))
print('RBRW =', known.get('RBRW', 'UNKNOWN'))
print('DFKC =', known.get('DFKC', 'UNKNOWN'))
print('SHOVEL =', known.get('SHOVEL', 'UNKNOWN'))
print('unknown names (first 60):', unk[:60])