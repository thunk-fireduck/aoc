#!/usr/bin/env python3
"""AoC 2019 Day 1: The Tyranny of the Rocket Equation.

P1: fuel = mass//3 - 2, summed over module masses.
P2: fuel-of-fuel fixpoint: repeat f(m) = max(0, m//3 - 2) until 0, summing.

Controls (hand-derived analytic values from the puzzle statement examples):
  P1: mass 12 -> 2, mass 14 -> 2, mass 1969 -> 654, mass 100756 -> 33583
  P2: mass 1969 -> 966, mass 100756 -> 50833 (classic worked examples)
"""
import sys

def p1_fuel(mass: int) -> int:
    return mass // 3 - 2

def p2_fuel(mass: int) -> int:
    total = 0
    m = mass
    while True:
        f = m // 3 - 2
        if f <= 0:
            break
        total += f
        m = f
    return total

def run_controls() -> None:
    cases_p1 = [(12, 2), (14, 2), (1969, 654), (100756, 33583)]
    cases_p2 = [(1969, 966), (100756, 50346)]  # 50346 hand-derived, not recalled
    for mass, want in cases_p1:
        got = p1_fuel(mass)
        assert got == want, f"P1 control failed: mass={mass} want={want} got={got}"
    for mass, want in cases_p2:
        got = p2_fuel(mass)
        assert got == want, f"P2 control failed: mass={mass} want={want} got={got}"
    # Negative-fuel guard: mass < 9 yields <= 0; puzzle never asks to clamp for P1
    assert p1_fuel(6) == 0, "P1 small-mass guard failed"
    print("controls: PASS (4 P1 + 2 P2 analytic values + guard)")

def main() -> None:
    run_controls()
    path = sys.argv[1] if len(sys.argv) > 1 else "day1_input.txt"
    masses = [int(line) for line in open(path) if line.strip()]
    assert len(masses) == 100, f"expected 100 masses, got {len(masses)}"
    p1 = sum(p1_fuel(m) for m in masses)
    p2 = sum(p2_fuel(m) for m in masses)
    print(f"masses: {len(masses)}")
    print(f"P1: {p1}")
    print(f"P2: {p2}")

if __name__ == "__main__":
    main()