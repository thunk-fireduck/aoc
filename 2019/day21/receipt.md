# AoC 2019 Day 21 — Springdroid Adventure

- P1 = 19357507 (hill-climb search, fitness=max droid column)
- P2 = 1142830249 (oracle-confirmed jump condition, hand-written)

## P2 winning script (10 logic lines + 5 no-op pad, terminated with RUN)
```
NOT A J
NOT B T
OR T J
NOT C T
OR T J
AND D J
NOT E T
NOT T T
OR H T
AND T J
```
Jump condition: J = (~A|~B|~C) & D & (E|H)
= (hole within next 3 tiles) AND (landing tile solid) AND (can walk or re-jump after landing).

## Lessons
- The P2 search plateaued at fit=10 because the fitness (frames survived) capped at the first hole; the fix was the *right boolean formula*, not more CPU.
- My "fresh" verification VM initially returned 967: I collapsed parameter mode 0 (position/indirect) into mode 1 (immediate). Three-strikes rule: write the test file fresh, but re-read the mode decoding.
- RUN mode changes physics vs WALK: P1 winner script dies at col 7 under RUN. Extended sensors E-I enable the (E|H) landing-safety term that WALK hull never needed.
