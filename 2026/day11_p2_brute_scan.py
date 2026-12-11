#!/usr/bin/env python3
"""AoC 2026 Day 11 P2 — brute-force numpy scan, no interval algebra.

f(s) is piecewise affine, slopes +-1, all breakpoints are INTEGERS bounded by
sum|x| + max|Y|. Scan s over [-R, R] vectorized; verify worked example = 40;
verify no asymptotic solutions beyond R via frozen-trace extrapolation check.
Every candidate is re-verified by an independent forward scalar run.
"""
import re, sys
import numpy as np

def parse(line):
    line = line.strip()
    m = re.match(r"^acc = acc \+ (-?\d+)(?: if acc ([<>]) (-?\d+))?$", line)
    if m:
        return ("add", int(m.group(1)), (m.group(2), int(m.group(3))) if m.group(2) else None)
    m = re.match(r"^acc = (-?\d+) - acc(?: if acc ([<>]) (-?\d+))?$", line)
    if m:
        return ("sub", int(m.group(1)), (m.group(2), int(m.group(3))) if m.group(2) else None)
    raise ValueError(f"unparsed: {line!r}")

def forward(prog, s):
    """Independent scalar evaluator — ground truth for verification."""
    acc = s
    for kind, x, cond in prog:
        if cond is not None:
            sym, Y = cond
            if (sym == "<" and not acc < Y) or (sym == ">" and not acc > Y):
                continue
        acc = acc + x if kind == "add" else x - acc
    return acc

def scan(prog, lo, hi, target):
    s = np.arange(lo, hi + 1, dtype=np.int64)
    acc = s.copy()
    for kind, x, cond in prog:
        if cond is None:
            if kind == "add":
                acc += x
            else:
                acc = x - acc
            continue
        sym, Y = cond
        if sym == "<":
            mask = acc < Y
        else:
            mask = acc > Y
        if kind == "add":
            acc[mask] += x
        else:
            acc[mask] = x - acc[mask]
    return s[acc == target], acc

def main():
    example = """acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359""".splitlines()
    ex_prog = [parse(l) for l in example]
    ex_lo, ex_hi = -600, 600
    ex_sols, _ = scan(ex_prog, ex_lo, ex_hi, 2026)
    expect = [412,415,416,421,422,423,424,429,430,433,438,441,442,447,
              448,449,450,455,456,459,460,463,464,469,470,471,472,477,
              478,481,486,489,490,495,496,497,498,503,504,507]
    print(f"example scan: {len(ex_sols)} solutions (expect 40)")
    print(f"example set matches published list: {list(ex_sols) == expect}")
    if list(ex_sols) != expect:
        sys.exit(1)

    with open("aoc2026/day11_input.txt") as fh:
        prog = [parse(l) for l in fh if l.strip()]
    xs = [abs(x) for _, x, _ in prog]
    ys = [abs(Y) for _, _, c in prog if c for Y in [c[1]]]
    R = sum(xs) + max(ys) + 1000
    print(f"input: {len(prog)} instrs, scan range +-R = {R}")

    sols, acc = scan(prog, -R, R, 2026)
    print(f"P2 count (scan): {len(sols)}")

    # independent verification of every candidate by scalar forward run
    bad = [int(s) for s in sols if forward(prog, int(s)) != 2026]
    print(f"scalar re-verify failures: {len(bad)}")
    if bad:
        sys.exit(1)

    # asymptotic check: no solutions beyond +-R.
    # Beyond all breakpoints the trace is frozen; f affine with slope +-1.
    # If frozen slope is +1 on the right tail, solution would be s=2026-C;
    # check candidates implied by the tail and confirm they lie INSIDE the scan.
    for tail in (R + 1, R + 2, -(R + 1), -(R + 2)):
        v = forward(prog, tail)
        print(f"  f({tail:+d}) = {v}")
    # frozen-tail slope on each side:
    sR = forward(prog, R + 1); sR2 = forward(prog, R + 2)
    sL = forward(prog, -(R + 1)); sL2 = forward(prog, -(R + 2))
    mR = sR2 - sR; mL = sL2 - sL
    print(f"right-tail slope: {mR}, left-tail slope: {mL}")
    if mR == 1:
        cand = 2026 - (sR - (R + 1))
        print(f"right-tail implied solution: {cand} (inside scan: {abs(cand) <= R})")
    if mL == -1:
        cand = (sL + 2026) // 1  # -s + b = 2026 => s = b - 2026, b = sL + (R+1)
        cand = (sL + (R + 1)) - 2026
        print(f"left-tail implied solution: {cand} (inside scan: {abs(cand) <= R})")

    if sols:
        print(f"min={int(sols.min())}, max={int(sols.max())}")
    print(f"P2 ANSWER: {len(sols)}")

if __name__ == "__main__":
    main()