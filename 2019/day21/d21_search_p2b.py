#!/usr/bin/env python3
"""D21 P2 search v2: parallel hill-climb, mutate logic lines only.
Usage: python3 d21_search_p2b.py SEED
Fitness: frames survived before death; win = damage integer printed.
"""
import random, sys, time
sys.path.insert(0, '.')
from d21_hull import run

PROG = [int(x) for x in open('day21_input.txt').read().strip().split(',')]
OPS = ['NOT', 'AND', 'OR']
XS = ['A','B','C','D','E','F','G','H','I','T','J']
YS = ['T', 'J']
SLOTS = [(o, x, y) for o in OPS for x in XS for y in YS]
NSLOT = int(sys.argv[1]) if len(sys.argv) > 1 else 77   # logic lines to search

def make_script(instrs):
    lines = [f"{o} {x} {y}" for (o, x, y) in instrs]
    while len(lines) < 15:
        lines.append("AND T T")
    return lines[:15]

def encode_run(lines):
    inp = []
    for l in lines:
        inp.extend(ord(c) for c in l); inp.append(10)
    inp.extend(ord(c) for c in "RUN\n")
    return inp

_cache = {}
def evaluate(instrs):
    key = tuple(instrs)
    if key in _cache: return _cache[key]
    out = run(PROG, encode_run(make_script(instrs)))
    big = [v for v in out if v > 255]
    if big:
        r = (10**9, True, big[0])
    else:
        txt = ''.join(chr(v) for v in out if v <= 255 and (32 <= v < 127 or v == 10))
        nframes = sum(1 for l in txt.splitlines() if '@' in l and all(c in '.#@ ' for c in l))
        r = (nframes, False, None)
    if len(_cache) < 200000: _cache[key] = r
    return r

def random_pop():
    return [random.choice(SLOTS) for _ in range(NSLOT)]

def mutate(instrs, rate=0.15):
    out = list(instrs)
    for i in range(len(out)):
        if random.random() < rate:
            out[i] = random.choice(SLOTS)
    return out

def climb(seed, iters, logf):
    best = list(seed)
    best_fit, won, dmg = evaluate(best)
    stall = 0
    for it in range(iters):
        if won: return best, True, dmg
        cand = mutate(best)
        f, w, d = evaluate(cand)
        if f > best_fit or (f == best_fit and random.random() < 0.2):
            best, best_fit, won = cand, f, w
            stall = 0
            if f > best_fit: logf(f"    improve fit={best_fit} it={it}", flush=True)
        else:
            stall += 1
            if stall > 250:
                best = mutate(best, rate=0.5)
                best_fit, won, d = evaluate(best)
                stall = 0
    return best, won, None

if __name__ == '__main__':
    seed_id = int(sys.argv[1])
    random.seed(seed_id)
    logf = open(f'/tmp/d21_p2b_{seed_id}.log', 'a', buffering=1)
    logf.write(f"=== seed {seed_id} t0={time.time():.0f} ===\n")
    t0 = time.time()
    for trial in range(200):
        base = random_pop()
        best, won, dmg = climb(base, 20000, logf)
        f, w, d = evaluate(best)
        logf.write(f"trial {trial}: fit={f} won={won} t={time.time()-t0:.0f}s\n")
        if won:
            logf.write("SCRIPT:\n" + "\n".join(make_script(best)) + f"\nDAMAGE={d}\n")
            print("WINNER", make_script(best), "DAMAGE:", d)
            sys.exit(0)
    logf.write("FAILED\n")