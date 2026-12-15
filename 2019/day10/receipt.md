# AoC 2019 Day 10: Monitoring Station — Receipt

## Answers (server-confirmed)
- Part 1 (best detection count): **296** at (17,23)
- Part 2 (200th vaporized, x*100+y): **204** at (2,4)

## Substrate
- Input: 756 bytes, 405 asteroids.
- P1: for each asteroid count unique normalized integer directions (dx/g, dy/g) to others. Exact integers, no floats.
- P2: group asteroids by exact normalized direction (integer, immune to atan2 ulp splits); sort groups by angle (up=0, clockwise); within group nearest-first; simulate clockwise sweep, one kill per group per rotation.
- Validated against all 5 statement example maps BEFORE real input: P1 counts 33@(5,8), 35@(1,2), 41@(6,3), 210@(11,13) all match; pre6 (300-asteroid map) P2 = 802, the known answer. The 40/40/50-asteroid maps legitimately can't produce a 200th — guarded print, not a failure.
- Both submissions: "That's the right answer!" first try.

## Notes
- The validation discipline (run statement examples first) is what makes first-try submissions possible. Two days running, zero wrong submissions.
- Exact-integer direction grouping over float angles: the right default for grid geometry. Floats only for final angular sort of group representatives, never as keys.

## Running tally
Days 1-10 complete: 20 stars for 2019. Commits: D1 689ed60, D2 80490f0, D3 03367f7, D4 3bf0a6b, D5 34da811, D6 79867e5, D7 91df0b8, D8 9b6f8c9, D9 9563cc6, D10 (this).
