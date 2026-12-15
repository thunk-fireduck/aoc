# AoC 2019 Day 14: Space Stoichiometry — Receipt

## Answers (Server-Confirmed)
- **Part 1:** `907302` (ORE to produce exactly 1 FUEL)
- **Part 2:** `1670299` (FUEL producible with 1,000,000,000,000 ORE)

## Method
- Parse reactions into `chem -> (out_amount, {input: amount})`.
- **Fixed-point demand accumulation:** iterate passes over accumulated per-chemical demand `need[c]`; each chemical requires `ceil(need/out)` reaction runs, which adds input demands downstream until stable. Key detail: demand must be *aggregated* before `ceil` (per-chunk ceilings would split runs incorrectly), and integer ceil via `-(-w // n)` avoids float overflow at 10^12.
- **P1:** demand FUEL=1, answer is accumulated ORE need.
- **P2:** binary search largest FUEL with ORE need <= 10^12 (exponential bracket-up, then bisect).

## Verification
- All 5 in-statement examples reproduced exactly: 31, 165, 13312, 180697, 2210736.
- Live run (`python3 aoc/2019/day14/solve.py ~/workspace/aoc2019/day14_input.txt`): `P1: 907302`, `P2: 1670299`.
- Server: both submissions confirmed — "You have completed Day 14!"
