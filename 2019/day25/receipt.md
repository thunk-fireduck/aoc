# AoC 2019 Day 25 — Cryostasis

- P1 answer: 2147502592 — server-confirmed ("That's the right answer!").
- P2 answer: 0 — the [Align the Warp Drive] form POSTs level=2 answer=0;
  submitted directly, server replied: "You use all fifty stars... Congratulations!
  You've finished every puzzle in Advent of Code 2019!"

## Route
19 rooms mapped via recursive DFS. Take all 8 safe items, drop traps.
Pressure-Sensitive Floor gate passes at carried weight 4 items:
antenna, candy cane, dehydrated water, hypercube.
Cockpit radio gives the keypad password = P1 answer. VM halts (opcode 99)
after the radio line — genuine program end, no further input expected.

## Files
- d25.py: Intcode VM (unbounded ints, rb, push_line/drain)
- solve25.py: DFS + goto + trace (working recursive explore)
- d25subsets.py: gate load-subset enumerator (produced the pass)
- d25min.py: minimal repro (gate + password + halt confirmation)
- input.txt: puzzle input
- receipt_p1.html / receipt_p2.html: server confirmations
