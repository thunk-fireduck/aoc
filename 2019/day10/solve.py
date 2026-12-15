#!/usr/bin/env python3
"""AoC 2019 Day 10: Monitoring Station. P1: best detection count. P2: 200th vaporized.
Exact integer direction grouping (no float angle keys)."""
import sys
from math import gcd, atan2, pi

def parse(path):
    asteroids = []
    for y, line in enumerate(open(path)):
        row = line.rstrip('\n')
        if not row: continue
        for x, c in enumerate(row):
            if c == '#':
                asteroids.append((x, y))
    return asteroids

def p1(asteroids):
    best = (None, -1)
    for (sx, sy) in asteroids:
        dirs = set()
        for (ax, ay) in asteroids:
            if (ax, ay) == (sx, sy): continue
            dx, dy = ax - sx, ay - sy
            g = gcd(abs(dx), abs(dy)) or 1
            dirs.add((dx//g, dy//g))
        if len(dirs) > best[1]:
            best = ((sx, sy), len(dirs))
    return best

def p2(asteroids, start, N=200):
    sx, sy = start
    groups = {}
    for (ax, ay) in asteroids:
        if (ax, ay) == (sx, sy): continue
        dx, dy = ax - sx, ay - sy
        g = gcd(abs(dx), abs(dy)) or 1
        d = (dx//g, dy//g)
        groups.setdefault(d, []).append((dx*dx + dy*dy, (ax, ay)))
    # angular order: up = (0,-1) is angle 0; clockwise (east=+x) increases angle
    def ang(d): return atan2(d[0], -d[1]) % (2*pi)
    keys = sorted(groups.keys(), key=ang)
    remaining = []
    for k in keys:
        # nearest first; tie-break deterministic (by position)
        remaining.append(sorted(groups[k], key=lambda t: (t[0], t[1][0], t[1][1])))
    killed = []
    while len(killed) < N and any(remaining):
        for g in remaining:
            if g:
                killed.append(g.pop(0)[1])
                if len(killed) >= N:
                    break
    return killed

def main():
    asteroids = parse(sys.argv[1])
    print(f"asteroids: {len(asteroids)}")
    (bx, by), cnt = p1(asteroids)
    print(f"P1: best at ({bx},{by}) detects {cnt}")
    killed = p2(asteroids, (bx, by))
    if len(killed) < 200:
        print(f"P2: only {len(killed)} asteroids, no 200th"); sys.exit(0)
    x200 = killed[199]
    print(f"P2: 200th vaporized at ({x200[0]},{x200[1]}) -> answer {x200[0]*100 + x200[1]}")

if __name__ == "__main__":
    main()
