#!/usr/bin/env python3
"""AoC 2019 Day 25 — Cryostasis: interactive IF-game driver.

VM semantics ported VERBATIM from aoc2019/d21.py (mode-aware param/paddr/rb).
The Machine blocks on opcode 3 until input bytes are pushed; we feed one
command per line, drain output until it blocks again, and log everything.

Usage: python3 d25.py [script_file]   (script = one command per line)
"""
import sys


class Machine:
    def __init__(self, program):
        self.mem = {i: v for i, v in enumerate(program)}
        self.rb = 0
        self.ip = 0
        self.inbuf = []
        self.halted = False
        self.out = []

    def get(self, a): return self.mem.get(a, 0)
    def put(self, a, v): self.mem[a] = v

    def push_line(self, line):
        self.inbuf.extend(ord(c) for c in line + '\n')

    def drain(self, limit=50_000_000):
        """Step until the machine blocks on input or halts. Returns output text."""
        n = 0
        while True:
            if n > limit:
                raise RuntimeError("instruction limit")
            if self.halted:
                break
            instr = self.get(self.ip)
            opcode = instr % 100
            modes = instr // 100
            m1 = modes % 10; modes //= 10
            m2 = modes % 10; modes //= 10
            m3 = modes % 10

            def param(nn, mode):
                a = self.ip + 1 + nn
                if mode == 2: return self.get(self.rb + self.get(a))
                elif mode == 1: return self.get(a)
                else: return self.get(self.get(a))
            def paddr(nn, mode):
                a = self.ip + 1 + nn
                if mode == 2: return self.rb + self.get(a)
                return self.get(a)

            if opcode == 99:
                self.halted = True
                break
            elif opcode == 1:
                self.put(paddr(2, m3), param(0, m1) + param(1, m2)); self.ip += 4
            elif opcode == 2:
                self.put(paddr(2, m3), param(0, m1) * param(1, m2)); self.ip += 4
            elif opcode == 3:
                if self.inbuf:
                    self.put(paddr(0, m1), self.inbuf.pop(0)); self.ip += 2
                    n += 1
                    continue
                break  # blocked on input
            elif opcode == 4:
                self.out.append(param(0, m1)); self.ip += 2
            elif opcode == 5:
                if param(0, m1): self.ip = param(1, m2)
                else: self.ip += 3
            elif opcode == 6:
                if not param(0, m1): self.ip = param(1, m2)
                else: self.ip += 3
            elif opcode == 7:
                self.put(paddr(2, m3), 1 if param(0, m1) < param(1, m2) else 0); self.ip += 4
            elif opcode == 8:
                self.put(paddr(2, m3), 1 if param(0, m1) == param(1, m2) else 0); self.ip += 4
            elif opcode == 9:
                self.rb += param(0, m1); self.ip += 2
            else:
                raise RuntimeError(f"bad opcode {opcode} at ip={self.ip}")
            n += 1
        text = ''.join(chr(o) for o in self.out if o != 0)
        self.out.clear()
        return text


def main():
    prog = [int(x) for x in open('day25_input.txt').read().strip().split(',')]
    m = Machine(prog)

    script = ['north']
    if len(sys.argv) > 1:
        script = [l.rstrip('\n') for l in open(sys.argv[1]) if l.strip()]

    log = open('d25_log.txt', 'w')
    for i, line in enumerate(script):
        m.push_line(line)
        text = m.drain()
        log.write(f"=== after '{line}' ===\n{text}\n")
        if m.halted:
            print(text)
            print("[HALTED]")
            log.close()
            return
    log.close()
    print("script complete; see d25_log.txt")


if __name__ == '__main__':
    main()