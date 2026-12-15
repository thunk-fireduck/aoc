#!/usr/bin/env python3
"""AoC 2019 D25 — THE single driver. DFS explorer + gate probe.

Fixes vs. earlier churn:
- parse() takes the LAST room header (ejection text contains two headers:
  the target room, then the room you're bounced back to).
- DFS keyed by room name, tracks floor items per visit.
- Never takes the escape pod (death).
"""
import re, sys, json
from d25 import Machine

prog = [int(x) for x in open('day25_input.txt').read().strip().split(',')]
m = Machine(prog)

def run(cmd):
    m.push_line(cmd)
    return m.drain()

OPP = {'north': 'south', 'south': 'north', 'east': 'west',
       'west': 'east', 'above': 'below', 'below': 'above'}

def room_of(t):
    hs = re.findall(r'== (.+?) ==', t)
    return hs[-1] if hs else None   # LAST header: where we actually ended up

def dirs_of(t):
    return re.findall(r'^- (north|south|east|west|above|below)\b', t, re.M)

def items_of(t):
    im = re.search(r'Items here:\n((?:- .+\n?)+)', t)
    return [l[2:].strip() for l in im.group(1).strip().split('\n')] if im else []

exits = {}       # room -> set(dirs)
floor = {}       # room -> set(items) (union over visits)
edges = {}       # (room,dir) -> actual room arrived
inv = []
cur = None
visited = set()

def observe(t):
    global cur
    r = room_of(t)
    if r:
        cur = r
        exits.setdefault(r, set()).update(dirs_of(t))
        its = items_of(t)
        if its:
            floor.setdefault(r, set()).update(its)
        return True
    return False

def try_move(d):
    t = run(d)
    before = cur
    observe(t)
    if cur != before:
        edges[(before, d)] = cur
        return cur
    return None

def explore(room):
    if room in visited:
        return
    visited.add(room)
    for d in sorted(exits.get(room, ())):
        if (room, d) in edges:
            continue
        # peek floor items first so we can take safe ones
        nb = try_move(d)
        if nb is None:
            continue
        explore(nb)
        # backtrack
        t = run(OPP[d])
        observe(t)
        if cur != room:
            print(f"WARN backtrack {room}->{nb}: ended in {cur}")

t = m.drain()
observe(t)
print("START:", cur)
explore(cur)

print(f"\nrooms visited: {len(visited)}")
print("edges:")
for (r, d), nb in sorted(edges.items()):
    print(f"  {r} --{d}--> {nb}")
print("\nfloor items:")
for r in sorted(floor):
    print(f"  {r}: {sorted(floor[r])}")
print("\nfull text of any non-room response seen (unique, first 200 chars):")
# re-scan log for gate messages
msgs = set()
for (cmd, txt) in getattr(explore, '_log', []):
    pass
json.dump({"visited": sorted(visited),
           "edges": {f"{r}|{d}": nb for (r, d), nb in edges.items()},
           "floor": {r: sorted(v) for r, v in floor.items()}},
          open('d25_edges.json', 'w'), indent=1)
print("wrote d25_edges.json")