#!/usr/bin/env python3
"""Hill-climb search over 15-instruction springscript programs for D21.
Fitness = max droid column reached before death (true progress); WIN if giant int output.
"""
import random, sys, time
sys.path.insert(0, '.')
from d21_hull import run, encode

PROG = [int(x) for x in open('day21_input.txt').read().strip().split(',')]
OPS = ['NOT', 'AND', 'OR']
XS = ['A', 'B', 'C', 'D', 'T', 'J']
YS = ['T', 'J']
SLOTS = [(o, x, y) for o in OPS for x in XS for y in YS]

def make_script(instrs):
    lines = [f"{o} {x} {y}" for (o, x, y) in instrs]
    while len(lines) < 15:
        lines.append("AND T T")
    return lines[:15]

def evaluate(instrs):
    """Return (fitness, won, damage). fitness = max droid col (progress)."""
    script = make_script(instrs)
    out = run(PROG, encode(script))
    big = [v for v in out if v > 255]
    if big:
        return (10**9, True, big[0])
    txt = ''.join(chr(v) for v in out if v <= 255 and (32 <= v < 127 or v == 10))
    maxcol = -1
    for l in txt.splitlines():
        if '@' in l and all(c in '.#@ ' for c in l):
            c = l.index('@')
            if c > maxcol: maxcol = c
    return (maxcol, False, None)

def random_pop():
    return [random.choice(SLOTS) for _ in range(15)]

def mutate(instrs, rate=0.12):
    out = list(instrs)
    for i in range(len(out)):
        if random.random() < rate:
            out[i] = random.choice(SLOTS)
    return out

def climb(seed, max_iters, log=print):
    best = list(seed)
    best_fit, won, dmg = evaluate(best)
    stall = 0
    for it in range(max_iters):
        if won:
            return best, True
        cand = mutate(best)
        f, w, d = evaluate(cand)
        if f > best_fit or (f == best_fit and random.random() < 0.3):
            best, best_fit = cand, f
            won = w
            stall = 0
        else:
            stall += 1
            if stall > 300:
                best = mutate(best, rate=0.4)
                best_fit, won, d = evaluate(best)
                stall = 0
        if it % 5000 == 0:
            log(f"  it={it} fit={best_fit}", flush=True)
    return best, won

if __name__ == '__main__':
    random.seed(2019)
    seed0 = [('NOT','A','J'),('NOT','B','T'),('AND','T','J'),('NOT','C','T'),
             ('AND','T','J'),('AND','D','J')]
    t0 = time.time()
    for trial in range(20):
        seed = random_pop() if trial else seed0
        best, won = climb(seed, 30000)
        f, w, dmg = evaluate(best)
        print(f"trial {trial}: fit={f} won={won} t={time.time()-t0:.0f}s", flush=True)
        if won:
            print("SCRIPT:", make_script(best))
            print("DAMAGE:", dmg)
            break
    else:
        print("ALL TRIALS FAILED", flush=True)