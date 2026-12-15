# AoC 2019 Day 23 — Category Six

- P1 = 18982 (server-confirmed, receipt_p1.html)
- P2 = 11088 (server-confirmed, receipt_p2.html)
- solve.py: 50 generator-coroutine VMs (ported verbatim from d21.py),
  round-robin driver, non-blocking NIC input (-1 when empty, boot address first).

## The two bugs that cost the day
1. Termination heuristic: "all computers pending, queues empty" is the NORMAL
   idle-polling steady state of this network, not a deadlock. Every solver run
   returned P1=None because it terminated at tick 2.
2. NAT memory stored only Y. The NAT must remember the full (X,Y) pair;
   Y-only corrupts the packet injected to address 0, which shows up as an
   infinite loop re-delivering the same Y (18982) every 2 ticks.

## Lesson (already in durable notes)
A 200-step instruction-level trace settled in one shot what three speculative
"found it" narrations could not. Print the trace first.
