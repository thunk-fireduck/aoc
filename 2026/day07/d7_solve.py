#!/usr/bin/env python3
"""AoC 2026 Day 7 Part 1 — Lava Flows / SHOVEL resolution.

Line types:
  X is at a,b
  Y is +dx,dy from X        (X may itself be unknown -> must resolve)
  Z is between X and Y      (Z = exact midpoint of X,Y)

Resolve SHOVEL transitively.
"""
import re, sys
from fractions import Fraction

lines = open(sys.argv[1] if len(sys.argv) > 1 else 'day7_input.txt').read().splitlines()

pos = {}          # name -> (x,y) known coords
edges = {}        # name -> resolver

re_at = re.compile(r'^(\w+) is at (-?\d+),(-?\d+)$')
re_from = re.compile(r'^(\w+) is ([+-]\d+),([+-]\d+) from (\w+)$')
re_bet = re.compile(r'^(\w+) is between (\w+) and (\w+)$')

unparsed = []
for ln in lines:
    ln = ln.strip()
    if not ln:
        continue
    m = re_at.match(ln)
    if m:
        pos[m.group(1)] = (int(m.group(2)), int(m.group(3)))
        continue
    m = re_from.match(ln)
    if m:
        edges[m.group(1)] = ('from', int(m.group(2)), int(m.group(3)), m.group(4))
        continue
    m = re_bet.match(ln)
    if m:
        edges[m.group(1)] = ('between', m.group(2), m.group(3))
        continue
    unparsed.append(ln)

print(f"lines={len(lines)} direct_pos={len(pos)} derived={len(edges)} unparsed={len(unparsed)}")
if unparsed:
    print("UNPARSED SAMPLE:", unparsed[:5])

memo = {}
def resolve(name, depth=0):
    if name in memo:
        return memo[name]
    if name in pos:
        memo[name] = pos[name]
        return pos[name]
    e = edges.get(name)
    if e is None:
        raise KeyError(f"unknown location {name!r}")
    if depth > 200:
        raise RecursionError(f"depth blowup at {name}")
    if e[0] == 'from':
        _, dx, dy, base = e
        bx, by = resolve(base, depth+1)
        memo[name] = (bx+dx, by+dy)
    else:
        _, a, b = e
        ax, ay = resolve(a, depth+1)
        bx, by = resolve(b, depth+1)
        mx = Fraction(ax+bx, 2); my = Fraction(ay+by, 2)
        memo[name] = (mx, my)
    return memo[name]

target = 'SHOVEL'
print(f"resolving {target} ...")
try:
    x, y = resolve(target)
    print(f"P1: SHOVEL = ({x},{y})")
    if not (isinstance(x, int) and isinstance(y, int)):
        print("WARNING: non-integer midpoint coordinates ->", type(x), type(y))
except KeyError as k:
    print("KEYERROR:", k)

# sanity: total resolvable graph
print("total resolvable from SHOVEL:", len(memo))