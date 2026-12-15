# AoC 2019 Day 7 — Amplification Circuit (2 stars)

## Results (server-confirmed)
- Part 1: 92663 — confirmed via p1_submit.html
- Part 2: 14365052 — confirmed via p2_submit.html ("That's the right answer! You have completed Day 7!")

## Method
- solve.py: standard Intcode VM (modes 0/1/2 semantics: mode1=immediate positional value, mode0=memory-of-address). P1 brute-forces 120 permutations of phases 0-4 through 5 amps in series.
- solve_p2.py: persistent amplifier ring. Each amp is a generator; phases 5-9 distinct (permutation search, 120 perms).

## The bug hunt (P2 took ~8 failed patches)
1. Opcode 5/6 immediate-vs-position inversion (mode0 semantics).
2. get/get2 mode digit indexing.
3. drive() returned None: amp0 drained bufs[4] before sampling.
4. Wrong P2 controls from memory ("phases 0,1,2,3,4") — actual statement examples: phases 9,8,7,6,5 -> 139629729 and 9,7,8,5,6 -> 18216. Fetched statement is ground truth.
5. FINAL: on StopIteration (amp halts mid-send), I `break`-ed BEFORE draining bufs[i] — discarding the outputs produced by the halt-inducing send. E's last output (the thruster signal) was lost. Fix: drain buffer even on halt; track e_last.
   - Arithmetic proof of diagnosis: 4363425 * 32 + 129 = 139629729 (returned value was exactly E's second-to-last output).

## Lesson
Generator-based coroutine models: a halted coroutine can still have pending output side effects. Drain-on-halt is mandatory. Also: hand-tracing arithmetic is evidence; hand-waving is not.

Stars: 14 total for 2019 after this (D1-D7).