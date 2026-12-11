#!/usr/bin/env python3
"""AoC 2026 Day 11 P2 — BACKWARD DP.

Key structural insight: every instruction has slope magnitude 1 (add c: slope +1;
X - acc: slope -1). F is piecewise affine with slope +-1. Count solutions as
|P_0 ∩ Z| where P_k = {acc values a entering instruction k such that executing
instructions k..182 yields 2026}. P_183 = {2026}. Pull back through each
instruction with exact integer interval arithmetic.

Backward steps:
  unconditional add c:  P_k = P_{k+1} - c            (shift)
  unconditional sub X:  P_k = X - P_{k+1}           (reflect)
  guarded (sym, Y):     P_k = (G ∩ f^{-1}(P_{k+1})) ∪ (~G ∩ P_{k+1})
where G = {a : a<Y} = (-inf, Y-1] or {a : a>Y} = [Y+1, +inf), f is the affine map.

Verify on worked example (must be exactly the 40 listed IDs), then measure
interval-count growth on the real input with a wall-clock self-limit.
"""
import re, sys, time

INF = 10**30  # sentinel for halflines; real values bounded by ~1e15

def parse(line):
    line = line.strip()
    m = re.match(r"^acc = acc \+ (-?\d+)(?: if acc ([<>]) (-?\d+))?$", line)
    if m:
        return ("add", int(m.group(1)), (m.group(2), int(m.group(3))) if m.group(2) else None)
    m = re.match(r"^acc = (-?\d+) - acc(?: if acc ([<>]) (-?\d+))?$", line)
    if m:
        return ("sub", int(m.group(1)), (m.group(2), int(m.group(3))) if m.group(2) else None)
    raise ValueError(f"unparsed: {line!r}")

def merge(intervals):
    """in-place-ish merge of sorted-by-lo disjoint list of (lo,hi) inclusive."""
    if not intervals:
        return []
    intervals.sort()
    out = [list(intervals[0])]
    for lo, hi in intervals[1:]:
        if lo <= out[-1][1] + 1:
            if hi > out[-1][1]:
                out[-1][1] = hi
        else:
            out.append([lo, hi])
    return [(a, b) for a, b in out]

def shift(P, d):
    return [(lo + d, hi + d) for lo, hi in P]

def reflect(P, X):
    # {a : X - a in P} = {X - p}
    return [(X - hi, X - lo) for lo, hi in P]

def intersect(P, lo_bound, hi_bound):
    out = []
    for lo, hi in P:
        nlo, nhi = max(lo, lo_bound), min(hi, hi_bound)
        if nlo <= nhi:
            out.append((nlo, nhi))
    return out  # P sorted => output sorted, already disjoint

def backward_step(P, kind, x, cond):
    if cond is None:
        if kind == "add":
            return merge(shift(P, -x))
        else:
            return merge(reflect(P, x))
    sym, Y = cond
    if kind == "add":
        true_img = shift(P, -x)      # a in G  => a+x in P  => a in P-x
        false_img = P                # a not in G => a in P
    else:
        true_img = reflect(P, x)     # a in G => X-a in P => a in X-P
        false_img = P
    if sym == "<":
        # G = a < Y  => a <= Y-1 ; ~G => a >= Y
        t = intersect(true_img, -INF, Y - 1)
        f = intersect(false_img, Y, INF)
    else:
        # G = a > Y => a >= Y+1 ; ~G => a <= Y
        t = intersect(true_img, Y + 1, INF)
        f = intersect(false_img, -INF, Y)
    return merge(t + f)

def forward(prog, s):
    acc = s
    for kind, x, cond in prog:
        if cond is not None:
            sym, Y = cond
            if (sym == "<" and not acc < Y) or (sym == ">" and not acc > Y):
                continue
        acc = acc + x if kind == "add" else x - acc
    return acc

def count_P0(prog):
    P = [(2026, 2026)]
    for kind, x, cond in reversed(prog):
        P = backward_step(P, kind, x, cond)
    return P

def main():
    # 1. worked example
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
    P0 = count_P0(ex_prog)
    sols = set()
    for lo, hi in P0:
        # P0 should be exactly the solution set; sanity: every point maps to 2026
        lo2, hi2 = max(lo, -10**6), min(hi, 10**6)
        # verify endpoints and a sample; full check below
        sols.add((lo, hi))
    # exhaustive check on [-1000, 1000]
    brute = [s for s in range(-1000, 1001) if forward(ex_prog, s) == 2026]
    expect = {412,415,416,421,422,423,424,429,430,433,438,441,442,447,
              448,449,450,455,456,459,460,463,464,469,470,471,472,477,
              478,481,486,489,490,495,496,497,498,503,504,507}
    print(f"example: P0 intervals={len(P0)} brute_in_window={len(brute)} exact={set(brute)==expect}", flush=True)
    print(f"example P0 = {P0}", flush=True)

    # 2. real input, per-step growth with wall-clock self-limit
    with open("aoc2026/day11_input.txt") as fh:
        prog = [parse(l) for l in fh if l.strip()]
    t_start = time.time()
    LIMIT = 1500.0  # wall-clock self-limit, seconds
    log = open("/tmp/backward_growth.log", "w")
    P = [(2026, 2026)]
    for i, (kind, x, cond) in enumerate(reversed(prog)):
        P = backward_step(P, kind, x, cond)
        el = time.time() - t_start
        if el > LIMIT:
            log.write(f"SELF-LIMIT at instr {i}: {len(P)} intervals, {el:.1f}s\n")
            log.flush()
            break
        if i < 20 or i % 5 == 0 or el > 60:
            tot = sum(hi - lo + 1 for lo, hi in P)
            log.write(f"instr {i}: {len(P)} intervals, measure={tot}, {el:.1f}s\n")
            log.flush()
    log.close()
    print("growth log written to /tmp/backward_growth.log", flush=True)

if __name__ == "__main__":
    main()