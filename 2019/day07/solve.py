#!/usr/bin/env python3
"""AoC 2019 Day 7: Amplification Circuit."""
import sys
from itertools import permutations

def run(prog, inputs):
    """Full intcode run consuming `inputs` list; returns (outputs, memory)."""
    m = list(prog)
    pc = 0
    it = iter(inputs)
    outputs = []
    while True:
        word = m[pc]
        op = word % 100
        modes = word // 100
        if op == 99:
            return outputs, m
        if op in (1, 2):
            def get(idx):
                addr = pc + 1 + idx
                mode = modes // (10 ** idx) % 10
                if mode == 1:
                    return m[addr]
                return m[m[addr]]
            a, b = get(0), get(1)
            val = a + b if op == 1 else a * b
            d = m[pc + 3]
            while len(m) <= d:
                m.append(0)
            m[d] = val
            pc += 4
        elif op == 3:
            d = m[pc + 1]
            while len(m) <= d:
                m.append(0)
            m[d] = next(it)
            pc += 2
        elif op == 4:
            addr = pc + 1
            mode = modes % 10
            outputs.append(m[addr] if mode == 1 else m[m[addr]])
            pc += 2
        elif op in (5, 6):
            addr0 = pc + 1
            mode0 = modes % 10
            v0 = m[addr0] if mode0 == 1 else m[m[addr0]]
            addr1 = pc + 2
            mode1 = modes // 10 % 10
            v1 = m[addr1] if mode1 == 1 else m[m[addr1]]
            if (v0 != 0) if op == 5 else (v0 == 0):
                pc = v1  # jump: honored exactly
            else:
                pc += 3
        elif op in (7, 8):
            def get2(idx):
                addr = pc + 1 + idx
                mode = modes // (10 ** idx) % 10
                if mode == 1:
                    return m[addr]
                return m[m[addr]]
            a, b = get2(0), get2(1)
            val = (1 if a < b else 0) if op == 7 else (1 if a == b else 0)
            d = m[pc + 3]
            while len(m) <= d:
                m.append(0)
            m[d] = val
            pc += 4
        else:
            raise ValueError(f"bad opcode {op}")

def amp_chain(prog, phases):
    """5 amps in series, each gets phase then running signal."""
    sig = 0
    for ph in phases:
        outs, _ = run(prog, [ph, sig])
        sig = outs[0]
    return sig

def main():
    # statement examples
    ex1 = [3,15,3,16,1002,16,10,16,1,16,15,15,4,15,99,0,0]
    assert amp_chain(ex1, (4,3,2,1,0)) == 43210
    ex2 = [3,23,3,24,1002,24,10,24,1002,23,-1,23,101,5,23,23,1,24,23,23,4,23,99,0,0]
    assert amp_chain(ex2, (0,1,2,3,4)) == 54321
    ex3 = [3,31,3,32,1002,32,10,32,1001,31,-2,31,1007,31,0,33,1002,33,7,33,1,33,31,31,1,32,31,31,4,31,99,0,0,0]
    assert amp_chain(ex3, (1,0,4,3,2)) == 65210
    print("P1 controls: PASS (43210, 54321, 65210)")

    prog = [int(x) for x in open(sys.argv[1] if len(sys.argv) > 1 else "day7_input.txt").read().strip().split(",")]
    best = 0
    for ph in permutations(range(5)):
        v = amp_chain(prog, ph)
        if v > best:
            best = v
    print(f"P1 answer: {best}")

if __name__ == "__main__":
    main()