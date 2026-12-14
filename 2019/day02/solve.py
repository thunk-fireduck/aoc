#!/usr/bin/env python3
"""AoC 2019 Day 2: 1202 Program Alarm (Intcode).

Semantics per fetched statement (day2_page.html):
- Each instruction is 4 words: opcode at pc, then three ADDRESSES a, b, dest.
- opcode 1: m[m[pc+3]] = m[a] + m[b]   (dest ADDRESS = m[pc+3])
- opcode 2: m[m[pc+3]] = m[a] * m[b]
- 99 halts; step pc += 4 per instruction.

Controls are the EXACT examples from the fetched statement:
  1,9,10,3,2,3,11,0,99,30,40,50 (no override)      -> m[0] == 3500
  1,0,0,0,99            (no override)               -> 2
  2,3,0,3,99            (no override)               -> 6
  2,4,4,5,99,0          (no override)               -> 9801 at m[5]
  1,1,1,4,99,5,6,0,99  (no override)               -> m[0] == 30
"""
import sys

def run(prog, noun=None, verb=None):
    m = list(prog)
    if noun is not None:
        m[1] = noun
    if verb is not None:
        m[2] = verb
    pc = 0
    while True:
        op = m[pc]
        if op == 99:
            return m
        a, b, dest = m[pc + 1], m[pc + 2], m[pc + 3]
        if op == 1:
            m[dest] = m[a] + m[b]
        elif op == 2:
            m[dest] = m[a] * m[b]
        else:
            raise ValueError(f"bad opcode {op} at pc={pc}")
        pc += 4

def controls():
    # explicit per-case checks (the 9801 case checks m[5], others check m[0])
    assert run([1, 9, 10, 3, 2, 3, 11, 0, 99, 30, 40, 50])[0] == 3500
    assert run([1, 0, 0, 0, 99])[0] == 2
    assert run([2, 3, 0, 3, 99])[3] == 6  # dest address 3, per statement
    assert run([2, 4, 4, 5, 99, 0])[5] == 9801
    assert run([1, 1, 1, 4, 99, 5, 6, 0, 99])[0] == 30
    print("controls: PASS (5 statement-exact examples)")

def main():
    controls()
    prog = [int(x) for x in open(sys.argv[1] if len(sys.argv) > 1 else "day2_input.txt").read().strip().split(",")]
    p1 = run(prog, 12, 2)[0]
    print(f"P1 (noun=12, verb=2): {p1}")
    target = 19690720
    found = None
    for noun in range(100):
        for verb in range(100):
            if run(prog, noun, verb)[0] == target:
                found = (noun, verb)
                break
        if found:
            break
    assert found, "no (noun, verb) hits target"
    noun, verb = found
    print(f"P2: noun={noun} verb={verb} -> 100*{noun}+{verb} = {100 * noun + verb}")

if __name__ == "__main__":
    main()