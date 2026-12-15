#!/usr/bin/env python3
"""AoC 2019 Day 11: Space Police.
Self-contained generator Intcode VM (sparse dict memory, relative base).
P1: count panels painted at least once starting on a black panel (0).
P2: render 8-letter registration identifier starting on a white panel (1).
"""
import sys

FONT_4X6 = {
    ".##.\n#..#\n#..#\n####\n#..#\n#..#": "A",
    "###.\n#..#\n###.\n#..#\n#..#\n###.": "B",
    ".##.\n#..#\n#...\n#...\n#..#\n.##.": "C",
    "####\n#...\n###.\n#...\n#...\n####": "E",
    "####\n#...\n###.\n#...\n#...\n#...": "F",
    ".##.\n#..#\n#...\n#.##\n#..#\n.###": "G",
    "#..#\n#..#\n####\n#..#\n#..#\n#..#": "H",
    ".###\n..#.\n..#.\n..#.\n..#.\n.###": "I",
    "..##\n...#\n...#\n...#\n#..#\n.##.": "J",
    "#..#\n#.#.\n##..\n#.#.\n#.#.\n#..#": "K",
    "#...\n#...\n#...\n#...\n#...\n####": "L",
    ".##.\n#..#\n#..#\n#..#\n#..#\n.##.": "O",
    "###.\n#..#\n#..#\n###.\n#...\n#...": "P",
    "###.\n#..#\n#..#\n###.\n#.#.\n#..#": "R",
    ".###\n#...\n#...\n.##.\n...#\n###.": "S",
    "#..#\n#..#\n#..#\n#..#\n#..#\n.##.": "U",
    "#...\n#...\n.#.#\n..#.\n..#.\n..#.": "Y",
    "####\n...#\n..#.\n.#..\n#...\n####": "Z",
}


def vm(program, input_box):
    mem = {i: v for i, v in enumerate(program)}
    rb = 0
    ip = 0

    def get(a):
        return mem.get(a, 0)

    def put(a, v):
        mem[a] = v

    while True:
        instr = get(ip)
        opcode = instr % 100
        modes = instr // 100
        m = [modes % 10, (modes // 10) % 10, (modes // 100) % 10]

        def val(n):
            mode = m[n]
            a = ip + 1 + n
            if mode == 2:
                return get(rb + get(a))
            if mode == 1:
                return get(a)
            return get(get(a))

        def addr(n):
            mode = m[n]
            a = ip + 1 + n
            return rb + get(a) if mode == 2 else get(a)

        if opcode == 99:
            return
        elif opcode == 1:
            put(addr(2), val(0) + val(1))
            ip += 4
        elif opcode == 2:
            put(addr(2), val(0) * val(1))
            ip += 4
        elif opcode == 3:
            put(addr(0), input_box["v"])
            ip += 2
        elif opcode == 4:
            yield val(0)
            ip += 2
        elif opcode == 5:
            ip = val(1) if val(0) else ip + 3
        elif opcode == 6:
            ip = val(1) if not val(0) else ip + 3
        elif opcode == 7:
            put(addr(2), 1 if val(0) < val(1) else 0)
            ip += 4
        elif opcode == 8:
            put(addr(2), 1 if val(0) == val(1) else 0)
            ip += 4
        elif opcode == 9:
            rb += val(0)
            ip += 2
        else:
            raise RuntimeError(f"bad opcode {opcode} at ip={ip}")


def run_robot(prog, start_color=0):
    dirs = [(0, -1), (1, 0), (0, 1), (-1, 0)]  # up, right, down, left
    colors = {(0, 0): start_color}
    pos = (0, 0)
    facing = 0
    painted = set()
    input_box = {"v": start_color}
    pair = []
    for out in vm(prog, input_box):
        pair.append(out)
        if len(pair) == 2:
            paint, turn = pair
            pair = []
            painted.add(pos)
            colors[pos] = paint
            facing = (facing + (1 if turn == 1 else -1)) % 4
            pos = (pos[0] + dirs[facing][0], pos[1] + dirs[facing][1])
            input_box["v"] = colors.get(pos, 0)
    return painted, colors


def render_grid(colors, on="#", off=" "):
    white = {p for p, c in colors.items() if c == 1}
    xs = [p[0] for p in white]
    ys = [p[1] for p in white]
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    return [
        "".join(on if (x, y) in white else off for x in range(x0, x1 + 1))
        for y in range(y0, y1 + 1)
    ]


def decode_grid(dot_rows):
    w = len(dot_rows[0])
    col_ink = [sum(1 for r in dot_rows if r[c] == "#") for c in range(w)]
    segs = []
    start = None
    for c in range(w):
        if col_ink[c] > 0:
            if start is None:
                start = c
        else:
            if start is not None:
                segs.append((start, c - 1))
                start = None
    if start is not None:
        segs.append((start, w - 1))
    letters = []
    for a, b in segs:
        glyph = "\n".join(r[a : b + 1].ljust(4, ".") for r in dot_rows)
        letters.append(FONT_4X6.get(glyph, "?"))
    return "".join(letters)


def test_example():
    seq = [1, 0, 0, 0, 1, 0, 1, 0, 0, 1, 1, 0, 1, 0]
    dirs = [(0, -1), (1, 0), (0, 1), (-1, 0)]
    colors = {}
    pos = (0, 0)
    facing = 0
    painted = set()
    for i in range(0, len(seq), 2):
        paint, turn = seq[i], seq[i + 1]
        painted.add(pos)
        colors[pos] = paint
        facing = (facing + (1 if turn == 1 else -1)) % 4
        pos = (pos[0] + dirs[facing][0], pos[1] + dirs[facing][1])
    assert len(painted) == 6, f"expected 6, got {len(painted)}"
    assert colors[(0, 0)] == 0 and colors[(1, -1)] == 1


def main():
    test_example()
    prog = [int(x) for x in open(sys.argv[1]).read().strip().split(",")]
    p1_painted, _ = run_robot(prog, start_color=0)
    print(f"P1: {len(p1_painted)}")

    _, p2_colors = run_robot(prog, start_color=1)
    space_rows = render_grid(p2_colors, on="#", off=" ")
    dot_rows = render_grid(p2_colors, on="#", off=".")
    decoded = decode_grid(dot_rows)
    print(f"P2: {decoded}")
    for row in space_rows:
        print(row)


if __name__ == "__main__":
    main()
