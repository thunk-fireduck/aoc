# Day 19: Tractor Beam — Receipt

## Results
- **P1: 9** — count of beam cells in the 10×10 area at the top-left corner. Server-accepted.
- **P2: 8071006** — smallest y at which a 100×100 axis-aligned square fits fully in the beam. Answer format: x·10000 + y for the square's top-left corner (x=807, y=1006). Server-accepted.

## Method
The drone program is a one-shot oracle: each (x,y) query is a fresh Intcode VM run (D9 engine, dict memory, relative base, huge ints). P1 is a direct 10×10 sum.

P2 required finding row edges L(y), R(y) of the widening beam wedge. The row predicate `pulled(x,y)` is an **interval predicate** in x (false below L, true on [L,R], false above R) — NOT globally monotone, so naive binary search over [0,cap] converges to the cap. Correct approach:
- **L(y):** stride-100 upward scan. Any beam interval of width ≥100 contains a multiple of 100, guaranteeing a hit; then binary-refine within the stride window.
- **R(y):** binary search on [L(y), cap], where the predicate is monotone (true then false).
- Scan y0 upward for the first row where R(y0) − L(y0+99) + 1 ≥ 100, then verify all 10,000 cells.

## Debugging arc (4 failed approaches before the fix)
1. Per-row binary search on xhi — broke because the monotone-predicate assumption fails at the row boundary.
2. Closed-form line fit — falsified when R(21) contradicted floor(11y/12).
3. Exponential L-scan (doubling from x=1) — skips wide beams landing between powers of 2; produced y0=1137 (server: "too high").
4. Stride-64 with unbounded cap — timeout on narrow rows (full 4M walk per row).

**Fix:** stride-100 scan with bounded cap (4y+20000), per-row caching. 93,835 VM runs in 12.6s.

## Lesson
A row predicate that is an interval (false-true-false) is not monotone; binary search over the full range converges to the cap. The fix was to bound the search to where the predicate is actually monotone, and to use stride sampling to guarantee hitting narrow beams. The exponential-scan approach was correct for narrow beams but skipped wide beams between powers of 2 — the opposite failure mode.