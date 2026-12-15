#!/usr/bin/env python3
"""AoC 2019 Day 19: Tractor Beam. Intcode drone grid (VM ported from Day 9).
P1: count beam cells in the 10x10 area at the top-left corner.
P2: smallest y at which a 100x100 axis-aligned square fits fully in the beam.
"""
import sys

# --- Intcode VM (dict memory, relative base, huge ints) — same engine as Day 9 ---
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

# --- Day 19 solver ---
def main():
    prog = [int(x) for x in open(sys.argv[1]).read().strip().split(',')]

    def pulled(x, y):
        return run(prog, [x, y])[-1]

    # P1: 10x10 count at top-left corner
    p1 = sum(pulled(x, y) for y in range(10) for x in range(10))
    print(f"P1: {p1}")

    # P2: row edge finder. The beam row predicate pulled(x,y) is an interval
    # predicate in x (false below L, true on [L,R], false above) — NOT globally
    # monotone, so naive binary search over [0,cap] breaks. Instead:
    #   L(y): stride-100 upward scan; any beam interval of width>=100 contains
    #         a multiple of 100, so it is guaranteed hit; then binary-refine.
    #   R(y): binary search on [L(y), cap], where the predicate is monotone.
    # Answer format (page-stated): x*10000 + y for the closest-fitting square.
    Lc, Rc = {}, {}

    def L(y):
        if y in Lc: return Lc[y]
        cap = 4 * y + 20_000  # left edge grows sublinearly; 10x margin
        x, res = 0, None
        while x <= cap:
            if pulled(x, y):
                lo, hi = max(0, x - 100), x
                while lo < hi:
                    mid = (lo + hi) // 2
                    if pulled(mid, y): hi = mid
                    else: lo = mid + 1
                res = lo
                break
            x += 100
        Lc[y] = res
        return res

    def R(y):
        if y in Rc: return Rc[y]
        l = L(y)
        if l is None:
            Rc[y] = None
            return None
        lo, hi = l, 8 * y + 100_000
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if pulled(mid, y): lo = mid
            else: hi = mid - 1
        Rc[y] = lo
        return lo

    p2 = None
    for y0 in range(1500):
        l_end = L(y0 + 99)
        r_start = R(y0)
        if l_end is None or r_start is None:
            continue
        if r_start - l_end + 1 >= 100:
            # candidate: verify all 100x100 cells are beam
            bad = sum(0 if pulled(x, y) else 1
                      for y in range(y0, y0 + 100)
                      for x in range(l_end, l_end + 100))
            if bad == 0:
                p2 = l_end * 10000 + y0
                print(f"P2: smallest y0={y0}, top-left x={l_end}")
                break

    print(f"P2: {p2}")
    print(f"ANSWER: {p2}")

if __name__ == "__main__":
    main()