#!/usr/bin/env python3
"""AoC 2019 Day 15: Oxygen System — repair droid explores the maze via Intcode VM."""
import sys
from collections import defaultdict, deque

N, S, W, E = 1, 2, 3, 4
DELTAS = {N: (0, -1), S: (0, 1), W: (-1, 0), E: (1, 0)}
OPP = {N: S, S: N, W: E, E: W}
DIRS = [N, S, W, E]


class IntcodeVM:
    """Generator VM: run() yields each opcode-4 output; opcode 3 pulls from input_fn."""

    def __init__(self, prog):
        self.mem = defaultdict(int, enumerate(prog))
        self.ip = 0
        self.rb = 0

    def _read(self, idx, mode):
        v = self.mem[idx]
        if mode == 0:
            return self.mem[v]
        if mode == 1:
            return v
        return self.mem[self.rb + v]

    def _addr(self, idx, mode):
        v = self.mem[idx]
        return v if mode == 0 else self.rb + v

    def run(self, input_fn):
        mem = self.mem
        while True:
            instr = mem[self.ip]
            op = instr % 100
            m1 = (instr // 100) % 10
            m2 = (instr // 1000) % 10
            m3 = (instr // 10000) % 10
            if op == 99:
                return
            if op == 1:
                mem[self._addr(self.ip + 3, m3)] = self._read(self.ip + 1, m1) + self._read(self.ip + 2, m2)
                self.ip += 4
            elif op == 2:
                mem[self._addr(self.ip + 3, m3)] = self._read(self.ip + 1, m1) * self._read(self.ip + 2, m2)
                self.ip += 4
            elif op == 3:
                mem[self._addr(self.ip + 1, m1)] = input_fn()
                self.ip += 2
            elif op == 4:
                val = self._read(self.ip + 1, m1)
                self.ip += 2
                yield val
            elif op == 5:
                self.ip = self._read(self.ip + 2, m2) if self._read(self.ip + 1, m1) != 0 else self.ip + 3
            elif op == 6:
                self.ip = self._read(self.ip + 2, m2) if self._read(self.ip + 1, m1) == 0 else self.ip + 3
            elif op == 7:
                mem[self._addr(self.ip + 3, m3)] = 1 if self._read(self.ip + 1, m1) < self._read(self.ip + 2, m2) else 0
                self.ip += 4
            elif op == 8:
                mem[self._addr(self.ip + 3, m3)] = 1 if self._read(self.ip + 1, m1) == self._read(self.ip + 2, m2) else 0
                self.ip += 4
            elif op == 9:
                self.rb += self._read(self.ip + 1, m1)
                self.ip += 2
            else:
                raise ValueError(f"bad opcode {op} at ip={self.ip}")


def explore(prog):
    """Full DFS of the maze. Status 2 (oxygen) is treated like a successful
    move for bookkeeping; we keep exploring until the stack empties so the
    walkable map is complete."""
    vm = IntcodeVM(prog)
    mailbox = deque()

    def input_fn():
        return mailbox.popleft()

    gen = vm.run(input_fn)

    tried = defaultdict(set)          # pos -> set of directions already sent
    walkable = set()                 # (x,y) cells the droid moved into
    start = (0, 0)
    walkable.add(start)
    stack = [(start, None)]          # (pos, dir used to arrive)
    oxygen = None

    while stack:
        pos, _ = stack[-1]
        pending = [d for d in DIRS if d not in tried[pos]]
        if pending:
            d = pending[0]
            tried[pos].add(d)
            mailbox.append(d)
            status = next(gen)
            dx, dy = DELTAS[d]
            new = (pos[0] + dx, pos[1] + dy)
            if status == 0:
                continue               # wall: stay at pos
            # status 1 or 2: droid moved to `new`
            walkable.add(new)
            if status == 2 and oxygen is None:
                oxygen = new
            stack.append((new, d))
        else:
            if len(stack) == 1:
                break
            pos, _ = stack.pop()
            parent, _ = stack[-1]
            dx, dy = pos[0] - parent[0], pos[1] - parent[1]
            cmd = {(0, -1): N, (0, 1): S, (-1, 0): W, (1, 0): E}[(dx, dy)]
            mailbox.append(OPP[cmd])
            status = next(gen)
            assert status in (1, 2), f"backtrack to {parent} returned status {status}"

    assert oxygen is not None, "never reached oxygen"
    return walkable, oxygen


def main():
    prog = [int(x) for x in open(sys.argv[1]).read().strip().split(",")]
    walkable, oxygen = explore(prog)
    start = (0, 0)

    # P1: BFS shortest path start -> oxygen
    seen = {start: 0}
    q = deque([start])
    while q:
        x, y = q.popleft()
        for d in DIRS:
            dx, dy = DELTAS[d]
            npos = (x + dx, y + dy)
            if npos in walkable and npos not in seen:
                seen[npos] = seen[(x, y)] + 1
                q.append(npos)
    p1 = seen[oxygen]
    print(f"P1: {p1}")

    # map print
    xs = [x for x, _ in walkable]
    ys = [y for _, y in walkable]
    print("map:")
    for y in range(min(ys), max(ys) + 1):
        print("".join("O" if (x, y) == oxygen else ("." if (x, y) in walkable else "?") for x in range(min(xs), max(xs) + 1)))

    # P2: oxygen fills all walkable cells; answer = max BFS distance from oxygen
    dist = {oxygen: 0}
    q = deque([oxygen])
    while q:
        x, y = q.popleft()
        for d in DIRS:
            dx, dy = DELTAS[d]
            npos = (x + dx, y + dy)
            if npos in walkable and npos not in dist:
                dist[npos] = dist[(x, y)] + 1
                q.append(npos)
    p2 = max(dist.values())
    print(f"P2: {p2}")


if __name__ == "__main__":
    main()
