# AoC 2019 Day 20 — Donut Maze

**P1 = 570, P2 = 7056** (both server-accepted, 2026-12-15).

## Model
- P1: plain BFS. Each 2-letter label has exactly two instances; entry cells
  (open '.' orthogonally adjacent to an instance) link across instances.
- P2: recursion levels. The page's rule, verbatim: at the outermost level only
  AA/ZZ function; all other *outer* (boundary-ring) labels are walls there. At
  level>0, outer labels bring you one level outward; inner labels always connect
  to a smaller copy (level+1). The missing piece that made ex3 work: classify
  each *instance* by position (boundary iff in outermost 2 rows/cols), delta =
  -1 for boundary-sourced portals (only from level>0), +1 for interior-sourced.
  BFS over (r, c, level); goal = ZZ entry at level 0.

## Validation
All three page examples reproduced exactly (26 / no-path / 396) before submitting.

## Lesson
Three consecutive wrong models all theorized the *direction* convention while the
real bug was instance-level classification. The page's Part Two text read verbatim
(settled it immediately), then a per-instance rule fell out. Read the page before
modeling — my own rule, broken twice more this session.
