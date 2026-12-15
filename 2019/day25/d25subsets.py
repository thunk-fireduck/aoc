#!/usr/bin/env python3
"""D25 subset oracle: the pressure gate compares total carried weight to a hidden
value. Verdicts are directional (HEAVY=too much, LIGHT=too little, PASS=exact).
Enumerate subsets (by count, then lexicographic) probing the gate each time;
the first PASS opens the way. Also checks verdict stability across probes."""
import re, sys
from collections import deque, Counter
from d25 import Machine

OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
prog = [int(x) for x in open('day25_input.txt').read().strip().split(',')]
m = Machine(prog)
TRACE = open('trace25_sub.log', 'w')

def run(cmd):
    if m.halted:
        return '[HALTED]'
    m.push_line(cmd)
    TRACE.write(f"\n>>> {cmd}\n"); TRACE.flush()
    try:
        t = m.drain(limit=2_000_000)
    except RuntimeError:
        t = '[SPIN]'
    TRACE.write(f"{t}\n"); TRACE.flush()
    return t

def room_of(t):
    hs = re.findall(r'== (.+?) ==', t)
    return hs[-1] if hs else None

pos = None
EDGES = {}
inv = []
visited = set()

def observe(t):
    global pos
    r = room_of(t)
    if r:
        pos = r
    for it in re.findall(r'You take the (.+?)\.', t):
        if it not in inv:
            inv.append(it)
    for it in re.findall(r'You drop the (.+?)\.', t):
        if it in inv:
            inv.remove(it)

def send(cmd):
    t = run(cmd)
    observe(t)
    return t

def move(d):
    b = pos
    t = send(d)
    if pos != b:
        EDGES.setdefault(b, {})[d] = pos
    return pos != b

def explore(room):
    if room in visited:
        return
    visited.add(room)
    for d in ('north', 'south', 'east', 'west'):
        b = pos
        if move(d):
            if pos not in visited:
                explore(pos)
            move(OPP[d])

def goto(target):
    if pos == target:
        return True
    prev = {pos: None}
    q = deque([pos])
    while q:
        r = q.popleft()
        if r == target:
            path = []
            node = r
            while prev[node] is not None:
                p, dd = prev[node]
                path.append(dd)
                node = p
            path.reverse()
            for d in path:
                assert move(d), f"replay stuck"
            return True
        for d in sorted(EDGES.get(r, {})):
            dest = EDGES[r][d]
            if dest not in prev:
                prev[dest] = (r, d)
                q.append(dest)
    return False

ITEMS = ['antenna', 'bowl of rice', 'candy cane', 'dark matter',
         'dehydrated water', 'hypercube', 'jam', 'manifold']

send('north')
explore(pos)
assert goto('Security Checkpoint'), f"no route; {sorted(visited)}"
print(f"at SecCheck, 19 rooms mapped")

# collect all 8 items by visiting their rooms (they're in SAFE_ROOMS)
ROOM_OF = {'Corridor': 'dehydrated water', 'Hallway': 'antenna',
           'Hot Chocolate Fountain': 'bowl of rice', 'Observatory': 'dark matter',
           'Passages': 'jam', 'Sick Bay': 'candy cane', 'Storage': 'hypercube',
           'Warp Drive Maintenance': 'manifold'}
# EDGES now knows everything; fetch items via goto
for room, it in sorted(ROOM_OF.items()):
    assert goto(room), room
    send(f"take {it}")
assert goto('Security Checkpoint')
print(f"inv: {sorted(inv)}")

def set_inv(want):
    """make actual inventory == want"""
    for it in ITEMS:
        have = it in inv
        if have and it not in want:
            send(f"drop {it}")
        elif not have and it in want:
            send(f"take {it}")
    assert sorted(inv) == sorted(want), f"desync {inv} != {want}"

def probe(want):
    """set inventory, send west, return label"""
    set_inv(want)
    if pos != 'Security Checkpoint':
        assert goto('Security Checkpoint')
    t = send('west')
    voice = re.findall(r'robotic voice says "([^"]+)"', t)
    v = voice[-1] if voice else t.strip()[:80]
    if 'lighter' in v:
        return 'LIGHT', t
    if 'heavier' in v:
        return 'HEAVY', t
    if 'complete' in v or 'proceed' in v:
        return 'PASS', t
    return f'OTHER:{v[:50]}', t

# First: stability check — probe empty 3x
stabs = [probe([])[0] for _ in range(3)]
print(f"empty x3: {stabs}")
if len(set(stabs)) > 1:
    print("VERDICTS UNSTABLE — detected value moves!")

# Subset search by size: try all sizes, lexicographic within size.
# Strategy: for each size k from 8 down, probe subsets; stop at first PASS.
from itertools import combinations
found = None
for k in range(8, -1, -1):
    for combo in combinations(ITEMS, k):
        lab, t = probe(list(combo))
        if lab == 'PASS':
            found = combo
            print(f"PASS with {k} items: {combo}")
            break
        if k <= 6 and lab not in ('LIGHT', 'HEAVY'):
            print(f"unexpected {lab} for {combo}")
    if found:
        break
    print(f"  size {k}: no pass ({len(list(combinations(ITEMS,k)))} subsets)")

if found:
    print(f"=== THROUGH THE GATE: pos={pos} inv={inv}")
    # explore onward from Pressure-Sensitive Floor / cockpit
    explore(pos)
    print(f"new rooms: {sorted(visited)}")
    for cmd in ('north', 'south', 'east', 'west', '2147502592', 'droids', 'santa'):
        if m.halted:
            print("HALTED")
            break
        t = send(cmd)
        body = t.strip()
        print(f"--- {cmd} ---\n{body[:200]}")
        if '2147502592' in body or 'airlock' in body.lower():
            print(">>> password accepted region!")
else:
    print("NO SUBSET PASSES — hypothesis wrong; inspect trace")
print(f"done: pos={pos} halted={m.halted}")