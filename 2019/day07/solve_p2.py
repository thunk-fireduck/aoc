#!/usr/bin/env python3
"""AoC 2019 Day 7 P2: feedback-loop amplifiers.
Generator design: amp yields ONLY 'in' requests; outputs accumulate in a shared
buffer (opcode 4 does NOT yield). Each send() advances the amp exactly one input.
Ring wiring: A.in <- [0, then E.outs]; amp i+1 .in <- amp i .outs; E.out -> thrusters."""
import sys
from itertools import permutations
from collections import deque

def amp_gen(prog, out_buf):
    m = list(prog)
    m.extend([0] * 200)
    pc = 0
    while True:
        op = m[pc] % 100
        if op == 99:
            return
        modes = m[pc] // 100
        if op == 3:
            v = yield 'in'
            m[m[pc + 1]] = v
            pc += 2
        elif op == 4:
            addr = pc + 1
            out_buf.append(m[addr] if modes % 10 == 1 else m[m[addr]])
            pc += 2
        elif op in (1, 2):
            def get(idx):
                addr = pc + 1 + idx
                mode = modes // (10 ** idx) % 10
                return m[addr] if mode == 1 else m[m[addr]]
            a, b = get(0), get(1)
            val = a + b if op == 1 else a * b
            d = m[pc + 3]
            while len(m) <= d: m.append(0)
            m[d] = val
            pc += 4
        elif op in (5, 6):
            v0 = m[pc + 1] if modes % 10 == 1 else m[m[pc + 1]]
            v1 = m[pc + 2] if modes // 10 % 10 == 1 else m[m[pc + 2]]
            if (op == 5 and v0 != 0) or (op == 6 and v0 == 0):
                pc = v1
            else:
                pc += 3
        elif op in (7, 8):
            def get2(idx):
                addr = pc + 1 + idx
                mode = modes // (10 ** idx) % 10
                return m[addr] if mode == 1 else m[m[addr]]
            a, b = get2(0), get2(1)
            val = (1 if a < b else 0) if op == 7 else (1 if a == b else 0)
            d = m[pc + 3]
            while len(m) <= d: m.append(0)
            m[d] = val
            pc += 4
        else:
            raise ValueError(f"bad opcode {op}")

def drive(phases, prog):
    bufs = [deque() for _ in range(5)]
    gens = [amp_gen(prog, bufs[i]) for i in range(5)]
    for g in gens:
        next(g)                          # prime: parked at first 'in' (phase input)
    halted = [False] * 5
    for i, (g, ph) in enumerate(zip(gens, phases)):
        try:
            g.send(ph)                     # consume phase; amp runs to next 'in' or halts
        except StopIteration:
            halted[i] = True
    queues = [deque() for _ in gens]
    queues[0].append(0)                    # first signal into A
    e_last = None                           # the thruster signal is E's LAST output
    while True:
        progressed = False
        for i in range(5):
            if halted[i]:
                continue
            while queues[i]:
                v = queues[i].popleft()
                progressed = True
                try:
                    gens[i].send(v)
                except StopIteration:
                    halted[i] = True
                    # NOTE: the halt-inducing send may still have produced outputs
                    # (side-effects landed in bufs[i]); we must drain them below.
                j = (i + 1) % 5             # ring: this amp's outputs feed the next
                while bufs[i]:
                    o = bufs[i].popleft()
                    if i == 4:
                        e_last = o           # thruster signal = E's last output
                    if not halted[j]:
                        queues[j].append(o)
        if not progressed:
            break
    return e_last

def main():
    ex1 = [3,26,1001,26,-4,26,3,27,1002,27,2,27,1,27,26,27,4,27,1001,28,-1,28,1005,28,6,99,0,0,5]
    assert drive((9,8,7,6,5), ex1) == 139629729
    ex2 = [3,52,1001,52,-5,52,3,53,1,52,56,54,1007,54,5,55,1005,55,26,1001,54,-5,54,1105,1,12,1,53,54,53,1008,54,0,55,1001,55,1,55,2,53,55,53,4,53,1001,56,-1,56,1005,56,6,99,0,0,0,0,10]
    assert drive((9,7,8,5,6), ex2) == 18216
    print("P2 controls: PASS (139629729, 18216)")
    prog = [int(x) for x in open(sys.argv[1] if len(sys.argv) > 1 else "day7_input.txt").read().strip().split(",")]
    best = 0
    for ph in permutations(range(5, 10)):
        v = drive(ph, prog)
        if v > best:
            best = v
    print(f"P2 answer: {best}")

if __name__ == "__main__":
    main()