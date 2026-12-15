#!/usr/bin/env python3
"""AoC 2019 Day 12: The N-Body Problem."""
import math
import re
import sys


def parse_moons(text):
    moons = []
    for line in text.strip().splitlines():
        nums = [int(n) for n in re.findall(r"-?\d+", line)]
        if len(nums) == 3:
            moons.append(nums)
    return moons


def step_axis(pos, vel):
    n = len(pos)
    for i in range(n):
        pi = pos[i]
        dv = 0
        for j in range(n):
            pj = pos[j]
            if pj > pi:
                dv += 1
            elif pj < pi:
                dv -= 1
        vel[i] += dv
    for i in range(n):
        pos[i] += vel[i]


def simulate_energy(moons, steps):
    n = len(moons)
    axes_p = [[m[a] for m in moons] for a in range(3)]
    axes_v = [[0] * n for _ in range(3)]
    for a in range(3):
        p, v = axes_p[a], axes_v[a]
        for _ in range(steps):
            step_axis(p, v)
    total = 0
    for i in range(n):
        pot = abs(axes_p[0][i]) + abs(axes_p[1][i]) + abs(axes_p[2][i])
        kin = abs(axes_v[0][i]) + abs(axes_v[1][i]) + abs(axes_v[2][i])
        total += pot * kin
    return total


def axis_period(init_pos):
    # Transition is strictly invertible: p = p' - v', v = v' - g(p),
    # so the first repeated state on any axis must be the initial state.
    assert len(init_pos) == 4
    p0, p1, p2, p3 = init_pos
    v0 = v1 = v2 = v3 = 0
    ip0, ip1, ip2, ip3 = p0, p1, p2, p3
    steps = 0
    while True:
        # Pairwise gravity (6 pairs)
        if p0 < p1:
            v0 += 1; v1 -= 1
        elif p0 > p1:
            v0 -= 1; v1 += 1
        if p0 < p2:
            v0 += 1; v2 -= 1
        elif p0 > p2:
            v0 -= 1; v2 += 1
        if p0 < p3:
            v0 += 1; v3 -= 1
        elif p0 > p3:
            v0 -= 1; v3 += 1
        if p1 < p2:
            v1 += 1; v2 -= 1
        elif p1 > p2:
            v1 -= 1; v2 += 1
        if p1 < p3:
            v1 += 1; v3 -= 1
        elif p1 > p3:
            v1 -= 1; v3 += 1
        if p2 < p3:
            v2 += 1; v3 -= 1
        elif p2 > p3:
            v2 -= 1; v3 += 1
        p0 += v0; p1 += v1; p2 += v2; p3 += v3
        steps += 1
        if (
            v0 == 0 and v1 == 0 and v2 == 0 and v3 == 0
            and p0 == ip0 and p1 == ip1 and p2 == ip2 and p3 == ip3
        ):
            return steps


def find_cycle(moons):
    periods = [axis_period([m[a] for m in moons]) for a in range(3)]
    return math.lcm(*periods), periods


def test_examples():
    ex1 = parse_moons(
        "<x=-1, y=0, z=2>\n<x=2, y=-10, z=-7>\n<x=4, y=-8, z=8>\n<x=3, y=5, z=-1>"
    )
    assert simulate_energy(ex1, 10) == 179
    c1, _ = find_cycle(ex1)
    assert c1 == 2772, f"ex1 cycle expected 2772, got {c1}"

    ex2 = parse_moons(
        "<x=-8, y=-10, z=0>\n<x=5, y=5, z=10>\n<x=2, y=-7, z=3>\n<x=9, y=-8, z=-3>"
    )
    assert simulate_energy(ex2, 100) == 1940
    c2, _ = find_cycle(ex2)
    assert c2 == 4686774924, f"ex2 cycle expected 4686774924, got {c2}"


def main():
    test_examples()
    moons = parse_moons(open(sys.argv[1]).read())
    p1 = simulate_energy(moons, 1000)
    p2, periods = find_cycle(moons)
    print(f"P1: {p1}")
    print(f"P2: {p2} (axis periods: x={periods[0]}, y={periods[1]}, z={periods[2]})")


if __name__ == "__main__":
    main()
