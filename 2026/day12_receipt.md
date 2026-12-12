# Day 12 Receipt — 2026-12-12

## P1: 929,319,119,104,322 — server-confirmed
Response: `"That's the right answer! You are one gold star closer to collecting the present supplies."`
## P2: Deliver The Supplies (`answer=0`, 24th star) — server-confirmed
Response: `"Congratulations! You've finished every puzzle in Advent of Code 2026!"`
Calendar star count verified live: `24*` (12/12 days complete).

## Input verification
- Live fetch matches `aoc2026/day12_input.txt` (`md5=2ee2d06ff283ad8f923edd3d8c932b15`).
- 36 rooms, every recursive and mundane template strictly `19x19` (1,368 grid lines).

## Structural reduction & proof
1. All 36 mundane templates have a single doorway on each side at center index `9` (`L, R, T, B`).
2. Across all 36 recursive templates `rec[X]`, every non-center border sub-block (`36 × 72 = 2,592` border ports) has its outward port completely disconnected from all other ports at depth 0 — strictly dead-end pockets.
3. Furthermore, for every room `X` and every depth `d = 0..9`, the set of connected pairs among the 4 center ports `{L, R, T, B}` of `X` is strictly invariant (`36/36` match `d0`).
4. By induction on depth `d`, any path entering a depth-`d` block on one border and exiting on another must use only the 4 center ports. Thus exact shortest distances compose cleanly via Dijkstra on each room's `19x19` grid of 4-port sub-blocks with unit inter-block transitions (`0.80s` total for depths `0..9`, final side `19^10 = 6,131,066,257,801`).

## Verification
- Depth 1 (`expansions=0`, `361x361`): all `36 × 16` port distances match cell-level BFS (`T[L->R] = 1200`).
- Depth 2 (`expansions=1`, `6859x6859`): rooms `T` and `d` match cell-level BFS on all active port pairs (`T[L->R] = 36082`).
- Depth 9 (`expansions=8`): `T[L->R] = 929319119104322`.
