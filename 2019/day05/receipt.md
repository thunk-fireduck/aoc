# AoC 2019 Day 5 — Sunny with a Chance of Asteroids

- Date: 2026-12-14
- P1 answer: 9938601 — server-confirmed RIGHT (9 test outputs 0, final diagnostic)
- P2 answer: 4283952 — server-confirmed RIGHT, banner "You have completed Day 5!" read verbatim
- Stars: 2/2
- Solver: solve.py. Controls = 12 statement example programs (echo 3,0,4,0,99; modes 1002,4,3,4,33; negatives 1101,100,-1,4,0; 6 compare-to-8 programs; 2 jump tests; larger 999/1000/1001 example), all pass.
- Semantics per fetched statement: opcode=rightmost 2 digits; modes digits left of it (param1=hundreds); write-destinations never immediate; jumps set IP exactly with NO auto-advance; pc += instruction length otherwise.
- Input: NOT committed per hard constraint
