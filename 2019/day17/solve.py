#!/usr/bin/env python3
"""AoC 2019 Day 17: Set and Forget — P1 + P2, self-contained.

Intcode VM: standard AoC 2019 semantics (position/immediate/relative modes,
opcode 9 relative base). Camera output gives the scaffold map.

P1: sum of alignment parameters (x*y, 0-indexed) over scaffold intersection
    cells ('#' with '#' N/S/E/W).
P2: The robot walks the scaffold. Compression rules (discovered empirically):
      - main routine line: <= 20 chars, comma-separated function names A/B/C
      - each function body: <= 20 chars, comma-separated tokens
      - a token is a move distance (walk n along facing) or L/R (rotate 90)
      - leaving the scaffold prints score 10; the scorer requires FULL coverage
        of every scaffold cell.
    Method: degree histogram {1:2, 2:301, 4:13} => exactly two odd vertices,
    both leaves, robot starts on one => Euler path exists. DFS for an Euler
    path (328 edges), tokenize to runs+turns, DP-pack the token stream into
    <= 3 distinct bodies of <= 20 chars with <= 10 main calls (2n-1 format),
    validate by local simulation (complete coverage, no drift), feed the live
    program, submit the emitted score.
"""
import sys
import os

sys.setrecursionlimit(20000)


# ---------------- Intcode VM ----------------
def run_interactive(prog, inputs, max_steps=50_000_000):
    mem = list(prog)
    rb = 0
    ip = 0
    inp_iter = iter(inputs)
    out = []

    def val(i):
        addr = ip + 1 + i
        mode = (mem[ip] // (10 ** (i + 2))) % 10
        p = mem[addr] if addr < len(mem) else 0
        if mode == 1:
            return p
        if mode == 2:
            return mem[p + rb] if p + rb < len(mem) else 0
        return mem[p] if p < len(mem) else 0

    def tgt(i):
        addr = ip + 1 + i
        mode = (mem[ip] // (10 ** (i + 2))) % 10
        p = mem[addr] if addr < len(mem) else 0
        if mode == 2:
            return p + rb
        if mode == 1:
            return addr
        return p

    def set_(idx, v):
        while len(mem) <= idx:
            mem.append(0)
        mem[idx] = v

    steps = 0
    while True:
        steps += 1
        if steps > max_steps:
            raise RuntimeError("runaway")
        op = mem[ip] % 100
        if op == 99:
            break
        if op == 1:
            set_(tgt(2), val(0) + val(1)); ip += 4
        elif op == 2:
            set_(tgt(2), val(0) * val(1)); ip += 4
        elif op == 3:
            set_(tgt(0), next(inp_iter)); ip += 2
        elif op == 4:
            out.append(val(0)); ip += 2
        elif op == 5:
            ip = val(1) if val(0) else ip + 3
        elif op == 6:
            ip = val(1) if not val(0) else ip + 3
        elif op == 7:
            set_(tgt(2), int(val(0) < val(1))); ip += 4
        elif op == 8:
            set_(tgt(2), int(val(0) == val(1))); ip += 4
        elif op == 9:
            rb += val(0); ip += 2
        else:
            raise RuntimeError(f"opcode {op} at ip={ip}")
    return out


def enc(s):
    return [ord(c) for c in s] + [10]


# ---------------- map parsing ----------------
def parse_camera(out):
    rows = []
    cur = []
    for v in out:
        if v == 10:
            rows.append("".join(cur)); cur = []
        else:
            cur.append(chr(v))
    if cur:
        rows.append("".join(cur))
    return rows


def camera_map(rows):
    W = max(len(r) for r in rows)
    rows = [r.ljust(W, ".") for r in rows]
    scaff = set()
    start = None
    for y, row in enumerate(rows):
        for x, c in enumerate(row):
            if c in "#^<>v":
                scaff.add((x, y))
            if c == "^":
                start = (x, y)
    return scaff, start, rows


# ---------------- P1 ----------------
def alignment_sum(scaff):
    total = 0
    for (x, y) in scaff:
        if all((x + dx, y + dy) in scaff
               for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            total += x * y  # 0-indexed, as the puzzle states
    return total


# ---------------- walk generation ----------------
def euler_path(scaff, start):
    adj = {}
    for p in scaff:
        x, y = p
        adj[p] = sorted(q for q in ((x-1, y), (x+1, y), (x, y-1), (x, y+1))
                        if q in scaff)
    E = sum(len(v) for v in adj.values()) // 2
    used = set()
    path = [start]

    def dfs(p, depth):
        if depth == E:
            return list(p)
        cands = [q for q in adj[p[-1]]
                 if (min(p[-1], q), max(p[-1], q)) not in used]
        # run-preferring: continue straight when possible (fewer tokens)
        if len(p) >= 2:
            dprev = (p[-1][0]-p[-2][0], p[-1][1]-p[-2][1])
            cands.sort(key=lambda q: 0 if (q[0]-p[-1][0], q[1]-p[-1][1]) == dprev else 1)
        for q in cands:
            e = (min(p[-1], q), max(p[-1], q))
            used.add(e); p.append(q)
            r = dfs(p, depth + 1)
            if r is not None:
                return r
            p.pop(); used.discard(e)
        return None

    return dfs(path, 0)


def tokenize(path):
    facing = (0, -1)
    toks = []
    run = 0

    def d(a, b):
        return (b[0]-a[0], b[1]-a[1])

    for i in range(1, len(path)):
        cur = d(path[i-1], path[i])
        if cur == facing:
            run += 1
            continue
        if run > 0:
            toks.append(run); run = 0
        if facing[0]*cur[0] + facing[1]*cur[1] == 0:
            cross = facing[0]*cur[1] - facing[1]*cur[0]
            toks.append('R' if cross > 0 else 'L')
        else:
            toks += ['R', 'R']
        facing = cur
        run = 1
    if run > 0:
        toks.append(run)
    return toks


def detok(toks, start):
    path = [start]
    x, y = start
    fx, fy = 0, -1
    for t in toks:
        if t in ('L', 'R'):
            if (fx, fy) == (0, -1): fx, fy = (1, 0) if t == 'R' else (-1, 0)
            elif (fx, fy) == (0, 1): fx, fy = (-1, 0) if t == 'R' else (1, 0)
            elif (fx, fy) == (1, 0): fx, fy = (0, 1) if t == 'R' else (0, -1)
            else: fx, fy = (0, -1) if t == 'R' else (0, 1)
        else:
            for _ in range(t):
                x += fx; y += fy
                path.append((x, y))
    return path


# ---------------- packer ----------------
def pack(seq, max_distinct=3, max_calls=10, max_block=20):
    """DP over token positions; state = set of distinct blocks used so far.
    Returns (n_calls, ordered chain of block strings) or None."""
    seq = [str(t) for t in seq]
    n = len(seq)
    # frontier: pos -> {frozenset(blocks): (calls, chain)}
    # NOTE: blocks are sliced over TOKENS (seq[pos:end]), never over the
    # serialized character string -- char slices split tokens mid-number.
    frontier = {0: {frozenset(): (0, [])}}
    best = None
    for pos in range(n):
        table = frontier.pop(pos, None)
        if not table:
            continue
        for blocks, (calls, chain) in table.items():
            for k in range(1, 25):
                end = pos + k
                if end > n:
                    break
                blk = ",".join(seq[pos:end])
                if len(blk) > max_block:
                    break
                nb = blocks if blk in blocks else blocks | {blk}
                if len(nb) > max_distinct:
                    continue
                nc = calls + 1
                if nc > max_calls:
                    continue
                if end == n:
                    if best is None or nc < best[0]:
                        best = (nc, chain + [blk])
                    continue
                t = frontier.setdefault(end, {})
                cur = t.get(nb)
                if cur is None or nc < cur[0]:
                    t[nb] = (nc, chain + [blk])
    return best


def simulate(main, funcs, start):
    """funcs: name -> token list. Returns visited set of cells."""
    x, y = start
    fx, fy = 0, -1
    visited = {(x, y)}
    for c in main.split(','):
        for t in funcs[c]:
            if t in ('L', 'R'):
                if t == 'R': fx, fy = -fy, fx
                else: fx, fy = fy, -fx
            else:
                for _ in range(t):
                    x += fx; y += fy
                    visited.add((x, y))
    return visited


# ---------------- driver ----------------
def main():
    inp_path = sys.argv[1]
    out_path = sys.argv[2] if len(sys.argv) > 2 else "d17_submission.txt"
    prog = [int(x) for x in open(inp_path).read().strip().split(",")]

    # P1: camera run, no input
    out = run_interactive(prog, [])
    rows = parse_camera(out)
    scaff, start, _ = camera_map(rows)
    p1 = alignment_sum(scaff)
    print(f"P1 alignment sum: {p1}")

    # P2: Euler walk -> tokenize -> pack -> validate -> feed live
    full = euler_path(scaff, start)
    assert full is not None, "no Euler path (unexpected)"
    toks = tokenize(full)
    assert detok(toks, start) == full, "roundtrip FAILED"
    print(f"euler walk: moves={len(full)-1} tokens={len(toks)} roundtrip=OK")

    r = pack([str(t) for t in toks], max_distinct=3, max_calls=10, max_block=20)
    assert r is not None, "packing failed"
    calls, chain = r
    seen = []
    for b in chain:
        if b not in seen:
            seen.append(b)
    assert len(seen) <= 3
    names = ['A', 'B', 'C']
    main_str = ",".join(names[seen.index(b)] for b in chain)
    print(f"main ({len(main_str)} chars): {main_str}")
    for nm, b in zip(names, seen):
        print(f"  func {nm} ({len(b)} chars): {b}")

    funcs = {nm: [p if p in ('L', 'R') else int(p) for p in b.split(',')]
             for nm, b in zip(names, seen)}
    visited = simulate(main_str, funcs, start)
    missing = scaff - visited
    assert not missing, f"local sim incomplete: {len(missing)} cells"
    print(f"local sim: complete coverage ({len(visited)} cells)")

    # AoC convention: A, B, then main, then 'n'
    inputs = enc(seen[0]) + enc(seen[1] if len(seen) > 1 else "R,1") \
        + enc(seen[2] if len(seen) > 2 else "R,1") + enc(main_str) + enc("n")
    out = run_interactive(prog, inputs)
    p2 = out[-1]
    print(f"P2 score from live program: {p2}")
    with open(out_path, "w") as f:
        f.write(main_str + "\n")
        for nm in names[:len(seen)]:
            f.write(",".join(str(t) for t in funcs[nm]) + "\n")
    print(f"P1={p1} P2={p2}")


if __name__ == "__main__":
    main()