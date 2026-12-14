#!/usr/bin/env python3
"""AoC 2019 Day 3: Crossed Wires.

Semantics per fetched statement:
- Wires start at central port (0,0). Moves R/L/U/D with step counts.
- P1: Manhattan distance to closest intersection; (0,0) excluded; self-crossing excluded.
- P2: fewest combined steps to an intersection; first-visit steps per fetched Part Two statement.

Controls are the statement's own worked examples (fetched from day3_page.html):
  R8,U5,L5,D3 / U7,R6,D4,L4                 -> 6 (lower-left crossing)
  R75,D30,R83,U83,L12,D49,R71,U7,L72 / ...  -> 159
  R98,U47,R26,D63,R33,U87,L62,D20,R33,U53,R51 / ... -> 135
"""
import sys

def parse_wire(s):
    x = y = 0
    pts = set()
    for mv in s.split(","):
        d, n = mv[0], int(mv[1:])
        for _ in range(n):
            x += {"R": 1, "L": -1, "U": 0, "D": 0}[d]
            y += {"U": 1, "D": -1, "L": 0, "R": 0}[d]
            pts.add((x, y))
    return pts

def crossings(w1, w2):
    return {p for p in (w1 & w2) if p != (0, 0)}

def p1(w1, w2):
    return min(abs(x) + abs(y) for (x, y) in crossings(w1, w2))

def steps_map(s):
    """position -> step count of FIRST visit (per Part Two statement)."""
    x = y = 0
    step = 0
    first = {}
    for mv in s.split(","):
        d, n = mv[0], int(mv[1:])
        for _ in range(n):
            x += {"R": 1, "L": -1, "U": 0, "D": 0}[d]
            y += {"U": 1, "D": -1, "L": 0, "R": 0}[d]
            step += 1
            if (x, y) not in first:
                first[(x, y)] = step
    return first

def p2(s1, s2):
    m1, m2 = steps_map(s1), steps_map(s2)
    return min(m1[p] + m2[p] for p in m1.keys() & m2.keys() if p != (0, 0))

def main():
    # statement controls
    assert p1(parse_wire("R8,U5,L5,D3"), parse_wire("U7,R6,D4,L4")) == 6
    assert p1(parse_wire("R75,D30,R83,U83,L12,D49,R71,U7,L72"),
               parse_wire("U62,R66,U55,R34,D71,R55,D58,R83")) == 159
    assert p1(parse_wire("R98,U47,R26,D63,R33,U87,L62,D20,R33,U53,R51"),
               parse_wire("U98,R91,D20,R16,D67,R40,U7,R15,U6,R7")) == 135
    print("controls: PASS (3 statement examples)")

    lines = [l.strip() for l in open(sys.argv[1] if len(sys.argv) > 1 else "day3_input.txt") if l.strip()]
    assert len(lines) == 2
    w1, w2 = parse_wire(lines[0]), parse_wire(lines[1])
    xs = crossings(w1, w2)
    print(f"intersections: {len(xs)}")
    print(f"P1 closest Manhattan distance: {min(abs(x)+abs(y) for x, y in xs)}")
    print(f"P2 fewest combined steps: {p2(lines[0], lines[1])}")

    # P2 statement controls
    assert p2("R8,U5,L5,D3", "U7,R6,D4,L4") == 30
    assert p2("R75,D30,R83,U83,L12,D49,R71,U7,L72",
              "U62,R66,U55,R34,D71,R55,D58,R83") == 610
    assert p2("R98,U47,R26,D63,R33,U87,L62,D20,R33,U53,R51",
              "U98,R91,D20,R16,D67,R40,U7,R15,U6,R7") == 410
    print("P2 controls: PASS (3 statement examples)")

if __name__ == "__main__":
    main()