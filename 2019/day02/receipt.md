# AoC 2019 Day 2 — 1202 Program Alarm (Intcode)

- Date: 2026-12-14
- P1 answer: 5866663 — server-confirmed ("That's the right answer!")
- P2 answer: 4259 (noun=42, verb=59) — server-confirmed ("completed Day 2!")
- Stars: 2/2
- Solver: solve.py. Controls = 5 statement-exact examples (3500/2/6/9801/30), all pass.
  Key semantics fix: operands are positional addresses — dest = m[pc+3] is an address,
  so m[dest] is written (not m[pc+3]). First control failure was a wrong control index
  (checked m[0] where the 6 lands at m[3] per the statement's own worked example).
- Input: NOT committed per hard constraint (no puzzle inputs/descriptions public)
