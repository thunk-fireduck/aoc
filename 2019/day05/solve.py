#!/usr/bin/env python3
"""AoC 2019 Day 5: Sunny with a Chance of Asteroids.

Intcode with parameter modes, per fetched statement:
- opcode = rightmost 2 digits of instruction word; modes are digits left of it,
  read right-to-left: param 1 mode = hundreds digit, param 2 = thousands, ...
- mode 0 position / mode 1 immediate. Write-destinations are never immediate.
- opcodes: 1 add, 2 mul, 3 input (store at its parameter), 4 output.
- pc advances by instruction length. Negatives allowed.

Statement example programs used as controls:
- 3,0,4,0,99            (echo input)
- 1002,4,3,4,33         (mode-1 mul -> 99 at address 4)
- 1101,100,-1,4,0       (find 100 + -1, store at position 4)
"""
import sys

def run(prog, inputs=()):
    m = list(prog)
    # zero-pad to cover every address touched by any instruction word
    pc = 0
    maxlen = len(m)
    it = iter(inputs if isinstance(inputs, (list, tuple)) else [inputs])
    outputs = []
    while True:
        word = m[pc]
        op = word % 100
        modes = word // 100
        if op == 99:
            return outputs, m
        def get(idx, write=False):
            addr = pc + 1 + idx
            mode = modes // (10 ** idx) % 10
            if write:
                mode = 0
            if mode == 1:
                return m[addr]  # immediate: value is the parameter itself
            return m[m[addr]]
        def set_dst(idx):
            return m[pc + 1 + idx]
        if op in (1, 2):
            a, b = get(0), get(1)
            val = a + b if op == 1 else a * b
            d = m[pc + 3]
            need = max(d, pc + 4)
            while len(m) <= need:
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
            outputs.append(get(0))
            pc += 2
        elif op in (5, 6):
            if (get(0) != 0) if op == 5 else (get(0) == 0):
                pc = get(1)  # jump: honored exactly, no auto-advance
            else:
                pc += 3
        elif op in (7, 8):
            a, b = get(0), get(1)
            val = (1 if a < b else 0) if op == 7 else (1 if a == b else 0)
            d = m[pc + 3]
            while len(m) <= d:
                m.append(0)
            m[d] = val
            pc += 4
        else:
            raise ValueError(f"bad opcode {op} at pc={pc}")

def main():
    # controls from fetched statement
    outs, _ = run([3, 0, 4, 0, 99], [42])
    assert outs == [42], outs
    outs, m = run([1002, 4, 3, 4, 33])
    assert m[4] == 99, m
    outs, m = run([1101, 100, -1, 4, 0])
    assert m[4] == 99, m
    # Part Two statement examples: compare-to-8 (output 1 iff condition holds)
    for prog, inp, want in [
        ([3,9,8,9,10,9,4,9,99,-1,8], 8, 1), ([3,9,8,9,10,9,4,9,99,-1,8], 9, 0),
        ([3,9,7,9,10,9,4,9,99,-1,8], 7, 1), ([3,9,7,9,10,9,4,9,99,-1,8], 9, 0),
        ([3,3,1108,-1,8,3,4,3,99], 8, 1), ([3,3,1108,-1,8,3,4,3,99], 7, 0),
        ([3,3,1107,-1,8,3,4,3,99], 7, 1), ([3,3,1107,-1,8,3,4,3,99], 9, 0),
    ]:
        outs, _ = run(prog, [inp])
        assert outs == [want], (prog, inp, outs, want)
    # jump tests
    outs, _ = run([3,12,6,12,15,1,13,14,13,4,13,99,-1,0,1,9], 0)
    assert outs == [0], outs
    outs, _ = run([3,3,1105,-1,9,1101,0,0,12,4,12,99,1], 1)
    assert outs == [1], outs
    # larger example: 999 below 8, 1000 equal, 1001 above
    big = [3,21,1008,21,8,20,1005,20,22,107,8,21,20,1006,20,31,1106,0,36,98,0,0,1002,21,125,20,4,20,1105,1,46,104,999,1105,1,46,1101,1000,1,20,4,20,1105,1,46,98,99]
    for inp, want in [(7, 999), (8, 1000), (9, 1001)]:
        outs, _ = run(big, [inp])
        assert outs == [want], (inp, outs, want)
    print("controls: PASS (3 + 6 + 3 statement programs)")

    prog = [int(x) for x in open(sys.argv[1] if len(sys.argv) > 1 else "day5_input.txt").read().strip().split(",")]
    outs, m = run(prog, [1])
    print(f"P1 outputs: {outs}")
    outs, m = run(prog, [5])
    print(f"P2 outputs: {outs}")

if __name__ == "__main__":
    main()