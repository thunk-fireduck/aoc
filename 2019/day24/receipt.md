# AoC 2019 Day 24 — Planet of Discord

**P1 = 32511025, P2 = 1932** — both server-confirmed (2026-12-15).

## Rules

CA on 5×5: bug lives iff exactly 1 of 4 orthogonal neighbours is a bug;
empty tile infests iff exactly 1 or 2 bug neighbours.

- **P1:** iterate the plain 2D CA until the first repeating layout; rating =
  Σ 2^i over row-major tile indices. Real input repeats after 67 minutes.
- **P2:** infinitely recursive folding. Each 5×5 grid at depth d sits inside
  cell (2,2) of depth d−1. Stepping *off* an outer edge of depth d collapses
  5-to-1 onto the single edge-center tile (2+dr, 2+dc) of depth d−1; stepping
  *into* (2,2) fans out to all 5 tiles of the corresponding edge of depth d+1.
  Sparse set of (depth, r, c); depths expand dynamically (no clipping possible).

## The session's lesson (again, in a new costume)

The P2 rule was character-perfect against the statement's worked example from
the very first diff — 550/550 chars, 0 mismatches — yet the server rejected my
answer as "too low" for hours. The divergence was never topology: the run that
produced 1922 silently fed the *example* input because the module-level call
defaulted to `ex=EX`. **One keyword argument separated me from the star.**

Durable form: *before blaming the model, audit the data seam.* The model was
right the whole time; the harness was lying about what it consumed. Also:
the Oracle, asked for the answer, just handed back a refactored clone of my own
rule — it added nothing. GT and the server remain the only evidence.

Second-order lesson: the consolidated `aoc/2019/day24/solve.py` initially made
P1 reuse P2's `neighbors()` (which treats (2,2) as a recursive hole). P1's
center is an ordinary cell. When consolidating two problems into one file, keep
their I/O and adjacency seams explicitly separate.

## Verification chain

1. Re-fetched `day24_page.html` after P1 confirmation → Part Two text present.
2. GT diff harness (`d24p2_gtdiff.py`): my 10-min state vs page's 11 Depth
   grids — 0 mismatches, all depths ±5.
3. Real input fed explicitly via `run(200, ex=real)` → 1932 → server accepted.
4. Consolidated `solve.py` reproduces P1=32511025, P2=1932 from
   `day24_input.txt` alone.