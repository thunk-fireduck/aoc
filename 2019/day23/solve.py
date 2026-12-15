#!/usr/bin/env python3
"""AoC 2019 D23: Category Six. 50 NICs, Intcode VM as generator coroutines.
VM body ported verbatim from d21.py (m = (instr//100) digit extraction, operands
at ip+1+n, opcode 9 relative base) — differential-tested against d21.run.
Driver: round-robin ticks; per tick each live computer resumes exactly ONE yield.
'an in' yield sets pending_in (answered next tick: boot address first, then
queued X/Y, else -1). An 'out' yield appends to that computer's output buffer;
completed (dest,X,Y) triples route immediately. Input never blocks; order is all
that matters. P1: first Y to 255. P2: NAT holds last Y; when the whole network
is idle (everyone pending/halted, no queues, no partial outputs) NAT forwards to
0; stop when the same Y reaches 0 twice in a row."""

def vm_gen(mem):
    def get(a): return mem.get(a, 0)
    def put(a, v): mem[a] = v
    ip = 0
    rb = 0
    while True:
        instr = get(ip)
        opcode = instr % 100
        modes = instr // 100
        m1 = modes % 10; modes //= 10
        m2 = modes % 10; modes //= 10
        m3 = modes % 10
        def param(n, mode):
            a = ip + 1 + n
            if mode == 2: return get(rb + get(a))
            elif mode == 1: return get(a)
            else: return get(get(a))
        def paddr(n, mode):
            a = ip + 1 + n
            if mode == 2: return rb + get(a)
            return get(a)
        if opcode == 99: return
        elif opcode == 1: put(paddr(2, m3), param(0, m1) + param(1, m2)); ip += 4
        elif opcode == 2: put(paddr(2, m3), param(0, m1) * param(1, m2)); ip += 4
        elif opcode == 3:
            v = yield ('in',)
            put(paddr(0, m1), v); ip += 2
        elif opcode == 4: yield ('out', param(0, m1)); ip += 2
        elif opcode == 5:
            if param(0, m1): ip = param(1, m2)
            else: ip += 3
        elif opcode == 6:
            if not param(0, m1): ip = param(1, m2)
            else: ip += 3
        elif opcode == 7: put(paddr(2, m3), 1 if param(0, m1) < param(1, m2) else 0); ip += 4
        elif opcode == 8: put(paddr(2, m3), 1 if param(0, m1) == param(1, m2) else 0); ip += 4
        elif opcode == 9: rb += param(0, m1); ip += 2
        else: raise RuntimeError('bad opcode %d at ip=%d' % (opcode, ip))

def simulate(prog, nat_mode=False):
    gens = [vm_gen(dict(enumerate(prog))) for _ in range(50)]
    inboxes = [[] for _ in range(50)]
    outbufs = [[] for _ in range(50)]
    pending = [False] * 50   # generator suspended at an 'in' yield
    booted = [False] * 50    # first input instruction delivers the NIC address
    halted = [False] * 50
    p1 = None
    nat_held = None
    prev_to_0 = None
    p2 = None
    tick = 0
    while True:
        tick += 1
        if tick > 50_000_000:
            return p1, p2
        for addr in range(50):
            if halted[addr]: continue
            g = gens[addr]
            try:
                if pending[addr]:
                    if not booted[addr]:
                        v = addr
                        booted[addr] = True
                    elif inboxes[addr]:
                        v = inboxes[addr].pop(0)
                    else:
                        v = -1
                    pending[addr] = False
                    r = g.send(v)
                else:
                    r = next(g)
                if r[0] == 'in':
                    pending[addr] = True
                else:
                    outbufs[addr].append(r[1])
                    buf = outbufs[addr]
                    while len(buf) >= 3:
                        dest = buf.pop(0); x = buf.pop(0); y = buf.pop(0)
                        if dest == 255:
                            if p1 is None:
                                p1 = y
                                if not nat_mode:
                                    return p1, None
                            nat_held = (x, y)
                        elif 0 <= dest < 50:
                            inboxes[dest].append(x)
                            inboxes[dest].append(y)
                        else:
                            print('anomalous dest', dest, flush=True)
            except StopIteration:
                halted[addr] = True
        all_booted = all(booted)
        if nat_mode:
            idle = all(pending[a] or halted[a] for a in range(50)) \
                   and not any(inboxes) and not any(outbufs)
            if idle and nat_held is not None:
                if nat_held == prev_to_0:
                    p2 = nat_held[1]
                    return p1, p2
                prev_to_0 = nat_held
                inboxes[0].append(nat_held[0])
                inboxes[0].append(nat_held[1])
        # NOTE: 'everyone pending, queues empty' is the NORMAL idle-polling
        # state of this network, not a deadlock. Never terminate on it.

def main():
    import sys
    prog = [int(x) for x in open('day23_input.txt').read().split(',')]
    p1, p2 = simulate(prog, nat_mode=False)
    print('P1 =', p1, flush=True)
    if len(sys.argv) > 1:
        p1, p2 = simulate(prog, nat_mode=True)
        print('P2 =', p2, flush=True)

if __name__ == '__main__':
    main()