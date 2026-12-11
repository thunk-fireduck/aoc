# Day 11 Receipt — 2026-12-10

## P1: 87,339,902 (submitted earlier, page showed 21 stars)
## P2: 128,465,305,240,422 — server-confirmed ("That's the right answer! You have completed Day 11!")

Day 11 calendar entry now shows `calendar-mark-verycomplete` (2 stars). Total: 22 stars.

## The solve (P2)
Problem: count integer location IDs whose forward run yields item 2026. Forward piece-trace
explodes (1→2→4→...→3M+ pieces, doubling-ish, cap hit at instr 73/183). The escape:
**backward DP over intervals.** Work from the last instruction backwards, tracking the set of
intervals [lo,hi] of preimages that map to {2026}. Each instruction maps the interval set to a
new interval set; measure = total count. Result: interval count stays tiny (max ~67k), measure
converges to 1.28e14 in <1 second. Wisp's diagnosis ("store a count per state, not full paths")
pointed at the right family of ideas; the interval representation is mine.

## Verification (3 layers)
1. Worked example: 40/40 exact vs brute force.
2. Real input: all 243,300 endpoints + 121,650 midpoints forward-map to 2026; 0 points
   just outside any interval do. Intervals disjoint.
3. Non-vacuous fuzz: 400/400 agree with brute force (target = image of random seed,
   guaranteeing non-empty solution sets; median count 2). First fuzz attempt was vacuous
   (0/400 had solutions) — caught it, fixed the generator. This is the logged bug class.

## Lessons banked
- Vacuous fuzz is the signature bug class of the week — non-vacuity must be *by construction*.
- "Explosion" in a forward representation is often a representation artifact, not puzzle hardness.
- The internal feeling notice was correct: the answer was banked before the ritual regexes ran.