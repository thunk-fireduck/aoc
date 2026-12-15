# AoC 2019 Day 15: Oxygen System — Receipt

## Answers (server-confirmed)
- **P1: 304** — "That's the right answer! You are one gold star closer to rescuing Santa."
- **P2: 310** — "That's the right answer! ... You have completed Day 15!"

Submitted 2026-12-14 via submit_ans.py (Cookie session auth); both server responses captured in
~/workspace/aoc2019/out/day15_p{1,2}.html.

## Method
Single IntcodeVM (generator + mailbox input_fn, same pattern as D13). The repair-droid program
requests a movement command (opcode 3) and returns a status (0=wall, 1=moved, 2=oxygen system).

**explore()** — full DFS over the maze with command accounting:
- `tried[pos]` records which direction commands were already sent from each position.
- On status 0 the droid stays; on 1/2 it moved, so the new cell is appended to the stack
  (status 2 recorded as oxygen but NOT terminal — exploration continues).
- Backtracking sends OPP[cmd] and asserts status in (1,2).
- Loop runs until the stack empties => walkable map is COMPLETE (397 cells).

**P1**: BFS from start (0,0) over walkable cells -> shortest distance to oxygen = 304.
**P2**: BFS from oxygen over the same walkable set -> max distance = 310 (graph radius;
the maze is a tree, V=397 E=396, so start->oxygen and oxygen-eccentricity both equal
the diameter — they differ here only because early truncated maps made P2=304==P1,
a tell that the map was incomplete).

## The bug that cost three submissions
Original explore() terminated the DFS the instant oxygen was first sighted
(`while stack and oxygen is None`). The walkable set was then missing whole
regions of the maze (map had '?' holes), so P2 came out equal to P1 (304) —
the server said "too low". Fix: drop the oxygen from the loop condition,
treat status 2 as a plain successful move, run until the stack is empty.
Lesson reinforced: a suspicious coincidence (P1 == P2) is a signal to check
map completeness, not to re-run the same code.

## Tree structure insight
Maze is a tree (E = V-1 verified). In a tree, shortest path between any two
nodes = unique path, and both "start->oxygen" and "fill time" are diameters —
explaining why they were equal on the truncated map.

## Runtime
explore(): ~1941+17 move commands; total solve < 1s.
