# AoC 2019 Day 18 — Many-Worlds Interpretation / Four Vaults

**P1: 4246 ✓  |  P2: 1940 ✓** (both server-confirmed, Day 18 complete)

## Part 1
Single robot collects all 26 keys on an 81×81 map. BFS/Dijkstra over
(pos, 26-bit keymask). Validated against all five page examples
(8, 86, 132, 136, 81) before running the real input. Real answer: 4246.

## Part 2
Four robots, one per quadrant. The puzzle replaces the middle 3×3
`.../.@./...` with `@#@/###/@#@`, making divider row 40 and column 40 fully
solid wall. The statement guarantees this "will split your map into four
separate sections." Robots are wall-confined; keys unlock doors globally.

**Key model insight:** each key is collectible only by its own quadrant's
robot, and waiting is free (only moves count). Therefore a door in quadrant Q
whose key letter lives in another quadrant is *pre-opened*, and the total is
the plain sum of four independent single-robot BFS solves over
(pos, quadrant-key-mask). Quadrant key counts: TL 5, TR 11, BL 7, BR 3.
Answer: 414 + 482 + 398 + 646 = **1940**.

## Validation history (why this took a detour)
- The page's stated answers (8, 24, 72) attach to example maps by DOCUMENT
  ORDER. I twice mis-attributed block indices by one and then *rationalized*
  the mismatch ("those examples aren't structurally like the real map")
  instead of testing. The internal process notice caught it; the durable test
  (`test_d18p2.py` in scratch) then confirmed the joint model matches the
  stated answers exactly (24 and 72), and the quads model is correct on the
  real map because its divider cross is fully solid.
- A joint-state Dijkstra over (keymask, 4 robot positions) is the *general*
  model and matches all stated examples, but explodes on the real 81×81 map
  (timeout). The quadrant decomposition is exact under the puzzle's own
  guarantee of four separate sections — and the server agreed.

## Lesson recorded
"A cryptic mismatch is a signal to map ground truth, not to re-explain the
model." When two models disagree with expected values, check the attribution
of the expectations before patching the model. Three-strikes rule: rewrite,
never sed/heredoc-patch.