#!/usr/bin/env python3
"""Minimal: fresh VM, fetch 4 gate items, pass gate, IMMEDIATELY send password.
Instrument halt: after each send, report halted + whether any output followed."""
import re, sys
from collections import deque
from d25 import Machine

OPP = {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}
prog = [int(x) for x in open('day25_input.txt').read().strip().split(',')]
m = Machine(prog)
TRACE = open('trace25_min.log', 'w')

def run(cmd):
    if m.halted:
        TRACE.write(f"\n>>> {cmd}\n[VM HALTED]\n"); TRACE.flush()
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

pos = None; EDGES = {}; inv = []; visited = set()

def observe(t):
    global pos
    r = room_of(t)
    if r: pos = r
    for it in re.findall(r'You take the (.+?)\.', t):
        if it not in inv: inv.append(it)
    for it in re.findall(r'You drop the (.+?)\.', t):
        if it in inv: inv.remove(it)

def send(cmd):
    t = run(cmd); observe(t); return t

def move(d):
    b = pos
    t = send(d)
    if pos != b: EDGES.setdefault(b, {})[d] = pos
    return pos != b

def explore(room):
    if room in visited: return
    visited.add(room)
    for d in ('north', 'south', 'east', 'west'):
        b = pos
        if move(d):
            if pos not in visited: explore(pos)
            move(OPP[d])

def goto(target):
    if pos == target: return True
    prev = {pos: None}; q = deque([pos])
    while q:
        r = q.popleft()
        if r == target:
            path = []; node = r
            while prev[node] is not None:
                p, dd = prev[node]; path.append(dd); node = p
            path.reverse()
            for d in path: assert move(d)
            return True
        for d in sorted(EDGES.get(r, {})):
            dest = EDGES[r][d]
            if dest not in prev:
                prev[dest] = (r, d); q.append(dest)
    return False

send('north')
explore(pos)
assert goto('Security Checkpoint')
ROOM_OF = {'Corridor': 'dehydrated water', 'Hallway': 'antenna',
           'Hot Chocolate Fountain': 'bowl of rice', 'Observatory': 'dark matter',
           'Passages': 'jam', 'Sick Bay': 'candy cane', 'Storage': 'hypercube',
           'Warp Drive Maintenance': 'manifold'}
# need the 4 winning items: antenna, candy cane, dehydrated water, hypercube
WIN = {'Hallway': 'antenna', 'Sick Bay': 'candy cane', 'Corridor': 'dehydrated water',
       'Storage': 'hypercube'}
for room, it in WIN.items():
    assert goto(room), room
    send(f"take {it}")
assert goto('Security Checkpoint')
print(f"inv before gate: {sorted(inv)}")
t = send('west')
v = re.findall(r'robotic voice says "([^"]+)"', t)
print(f"gate: {v[-1][:70] if v else t[:70]}")
print(f"halted after gate west: {m.halted}")
print(f"inbuf pending: {len(m.inbuf)}")
if not m.halted:
    # immediately type the password
    t = send('2147502592')
    print(f"password reply: {t[:300]}")
    print(f"halted after password: {m.halted}")
    # probe surroundings
    for cmd in ('north', 'south', 'east', 'west', 'inv', 'droids'):
        if m.halted: break
        t = send(cmd)
        print(f"--- {cmd}: {t.strip()[:120]}")
else:
    print("VM halted during gate passage — investigate trace tail")
    print("trace tail:\n", open('trace25_min.log').read()[-600:])