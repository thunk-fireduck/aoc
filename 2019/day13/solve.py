#!/usr/bin/env python3
"""AoC 2019 Day 13: Care Package."""
from collections import defaultdict
import sys


class IntcodeVM:
    def __init__(self, prog):
        self.mem = defaultdict(int, enumerate(prog))
        self.ip = 0
        self.rb = 0
        self.halted = False

    def _get_modes(self, instr):
        op = instr % 100
        m1 = (instr // 100) % 10
        m2 = (instr // 1000) % 10
        m3 = (instr // 10000) % 10
        return op, (m1, m2, m3)

    def _read(self, idx, mode):
        val = self.mem[idx]
        if mode == 0:
            return self.mem[val]
        if mode == 1:
            return val
        if mode == 2:
            return self.mem[self.rb + val]
        raise ValueError(f"bad read mode {mode}")

    def _addr(self, idx, mode):
        val = self.mem[idx]
        if mode == 0:
            return val
        if mode == 2:
            return self.rb + val
        raise ValueError(f"bad write mode {mode}")

    def run(self, input_fn=None):
        """Yield outputs; call input_fn() when opcode 3 needs input."""
        mem = self.mem
        while not self.halted:
            op, (m1, m2, m3) = self._get_modes(mem[self.ip])
            if op == 99:
                self.halted = True
                return
            elif op == 1:
                a = self._read(self.ip + 1, m1)
                b = self._read(self.ip + 2, m2)
                mem[self._addr(self.ip + 3, m3)] = a + b
                self.ip += 4
            elif op == 2:
                a = self._read(self.ip + 1, m1)
                b = self._read(self.ip + 2, m2)
                mem[self._addr(self.ip + 3, m3)] = a * b
                self.ip += 4
            elif op == 3:
                if input_fn is None:
                    raise RuntimeError("Input requested without input_fn")
                mem[self._addr(self.ip + 1, m1)] = input_fn()
                self.ip += 2
            elif op == 4:
                val = self._read(self.ip + 1, m1)
                self.ip += 2
                yield val
            elif op == 5:
                a = self._read(self.ip + 1, m1)
                b = self._read(self.ip + 2, m2)
                self.ip = b if a != 0 else self.ip + 3
            elif op == 6:
                a = self._read(self.ip + 1, m1)
                b = self._read(self.ip + 2, m2)
                self.ip = b if a == 0 else self.ip + 3
            elif op == 7:
                a = self._read(self.ip + 1, m1)
                b = self._read(self.ip + 2, m2)
                mem[self._addr(self.ip + 3, m3)] = 1 if a < b else 0
                self.ip += 4
            elif op == 8:
                a = self._read(self.ip + 1, m1)
                b = self._read(self.ip + 2, m2)
                mem[self._addr(self.ip + 3, m3)] = 1 if a == b else 0
                self.ip += 4
            elif op == 9:
                self.rb += self._read(self.ip + 1, m1)
                self.ip += 2
            else:
                raise ValueError(f"bad opcode {op} at ip={self.ip}")


def solve_part1(prog):
    vm = IntcodeVM(prog)
    out = list(vm.run())
    assert len(out) % 3 == 0
    screen = {}
    for i in range(0, len(out), 3):
        x, y, tid = out[i], out[i + 1], out[i + 2]
        screen[(x, y)] = tid
    return sum(1 for v in screen.values() if v == 2)


def solve_part2(prog):
    patched = list(prog)
    patched[0] = 2
    vm = IntcodeVM(patched)

    screen = {}
    ball_x = 0
    paddle_x = 0
    score = 0
    steps = 0

    def joystick():
        nonlocal steps
        steps += 1
        if ball_x < paddle_x:
            return -1
        if ball_x > paddle_x:
            return 1
        return 0

    gen = vm.run(input_fn=joystick)
    while True:
        try:
            x = next(gen)
            y = next(gen)
            val = next(gen)
        except StopIteration:
            break
        if x == -1 and y == 0:
            score = val
        else:
            screen[(x, y)] = val
            if val == 3:
                paddle_x = x
            elif val == 4:
                ball_x = x

    remaining_blocks = sum(1 for v in screen.values() if v == 2)
    assert remaining_blocks == 0, f"Game ended with {remaining_blocks} blocks left"
    return score, steps


def main():
    prog = [int(x) for x in open(sys.argv[1]).read().strip().split(",")]
    p1 = solve_part1(prog)
    p2, steps = solve_part2(prog)
    print(f"P1: {p1}")
    print(f"P2: {p2} (cleared in {steps} frames)")


if __name__ == "__main__":
    main()
