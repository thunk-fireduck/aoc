#!/usr/bin/env python3
"""AoC 2019 Day 6: Universal Orbit Map."""
import sys

def parse(lines):
    parent = {}
    for ln in lines:
        a, b = ln.strip().split(')')
        parent[b] = a
    return parent

def _depth(parent, x):
    d = 0
    while x in parent:
        x = parent[x]; d += 1
    return d

def _lift(parent, x, target_depth):
    while _depth(parent, x) > target_depth:
        x = parent[x]
    return x

def p1(parent):
    total = 0
    for obj in parent:
        total += _depth(parent, obj)
    return total

def p2(parent):
    # YOU/SAN are keys; their VALUES are the anchors they orbit.
    # transfers = tree distance between the two anchors = da+db-2*depth(LCA)
    ya = parent['YOU']; sa = parent['SAN']
    da, db = _depth(parent, ya), _depth(parent, sa)
    if da > db:
        ya = _lift(parent, ya, db)
    elif db > da:
        sa = _lift(parent, sa, da)
    while ya != sa:
        ya = parent[ya]; sa = parent[sa]
    lca = _depth(parent, ya)
    return da + db - 2 * lca

def main():
    ex = ["COM)B","B)C","C)D","D)E","E)F","B)G","G)H","D)I","E)J","J)K","K)L"]
    assert p1(parse(ex)) == 42
    ex2 = ex + ["K)YOU", "I)SAN"]
    assert p2(parse(ex2)) == 4, p2(parse(ex2))
    print("P1 control: PASS (42)"); print("P2 control: PASS (4)")
    parent = parse(open(sys.argv[1] if len(sys.argv) > 1 else "day6_input.txt").read().strip().splitlines())
    print(f"P1 answer: {p1(parent)}")
    print(f"P2 answer: {p2(parent)}")

if __name__ == "__main__":
    main()