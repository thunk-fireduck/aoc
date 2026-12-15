#!/usr/bin/env python3
"""AoC 2019 Day 9: Sensor Boost. Intcode + relative base (opcode 9), dict memory, huge ints."""
import sys

def run(program, inputs):
    mem = {i: v for i, v in enumerate(program)}
    rb = 0
    ip = 0
    inp = list(inputs)
    out = []
    def get(a): return mem.get(a, 0)
    def put(a, v): mem[a] = v
    while True:
        instr = get(ip)
        opcode = instr % 100
        modes = instr // 100
        m1 = modes % 10; modes //= 10
        m2 = modes % 10; modes //= 10
        m3 = modes % 10
        def param(n, mode):
            a = ip + 1 + n
            if mode == 2:  # relative
                return get(rb + get(a))
            elif mode == 1:  # immediate
                return get(a)
            else:  # position
                return get(get(a))
        def paddr(n, mode):
            a = ip + 1 + n
            if mode == 2:
                return rb + get(a)
            return get(a)
        if opcode == 99:
            return out
        elif opcode == 1:
            put(paddr(2, m3), param(0, m1) + param(1, m2)); ip += 4
        elif opcode == 2:
            put(paddr(2, m3), param(0, m1) * param(1, m2)); ip += 4
        elif opcode == 3:
            if not inp: raise StopIteration("input requested, none left")
            put(paddr(0, m1), inp.pop(0)); ip += 2
        elif opcode == 4:
            out.append(param(0, m1)); ip += 2
        elif opcode == 5:
            if param(0, m1): ip = param(1, m2)
            else: ip += 3
        elif opcode == 6:
            if not param(0, m1): ip = param(1, m2)
            else: ip += 3
        elif opcode == 7:
            put(paddr(2, m3), 1 if param(0, m1) < param(1, m2) else 0); ip += 4
        elif opcode == 8:
            put(paddr(2, m3), 1 if param(0, m1) == param(1, m2) else 0); ip += 4
        elif opcode == 9:
            rb += param(0, m1); ip += 2
        else:
            raise RuntimeError(f"bad opcode {opcode} at ip={ip}")

def main():
    prog = [int(x) for x in open(sys.argv[1]).read().strip().split(',')]
    # controls from statement
    print("ctrl1 (self-copy):", run([109,1,204,-1,1001,100,1,100,1008,100,16,101,1006,101,0,99], [])[:5], "len", len(run([109,1,204,-1,1001,100,1,100,1008,100,16,101,1006,101,0,99], [])))
    print("ctrl2 (16-digit):", run([1102,34915192,34915192,7,4,7,99,0], []))
    print("ctrl3 (big num):", run([104,1125899906842624,99], []))
    p1 = run(prog, [1])
    print("P1 (BOOST keycode, input=1):", p1[-1], "total outputs:", len(p1))
    p2 = run(prog, [2])
    print("P2 (sector destruction, input=2):", p2[-1], "total outputs:", len(p2))

if __name__ == "__main__":
    main()
