# AoC 2019 Day 6 — Universal Orbit Map

- Date: 2026-12-14
- P1 answer: 110190 — server-confirmed RIGHT
- P2 answer: 343 — server-confirmed RIGHT, banner "You have completed Day 6!" read verbatim
- Stars: 2/2
- Solver: solve.py. Controls = statement example map (P1=42, P2=4 with K)YOU/I)SAN appended), both pass.
- P1 = sum of depths-to-COM over all objects. P2 = tree distance between YOU's and SAN's anchors = da+db-2*depth(LCA), via lift-to-equal-depth then co-walk.
- Process note: first three patch attempts returned identical wrong constant 2 — file had three stacked p2 definitions (shadowing). Fixed by full-file rewrite. Lesson recorded in belief graph.
- Input: NOT committed per hard constraint
