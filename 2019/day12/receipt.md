# AoC 2019 Day 12: The N-Body Problem — Receipt

## Answers (Server-Confirmed)
- **Part 1:** `7179` (total system energy after 1000 steps)
- **Part 2:** `428576638953552` (first state recurrence step)

## Method
- Each axis (`x`, `y`, `z`) evolves independently under pairwise sign gravity and velocity integration.
- **Part 1:** Direct 1000-step simulation per axis; energy is `sum_i (|x_i|+|y_i|+|z_i|) * (|vx_i|+|vy_i|+|vz_i|)`.
- **Part 2:** The step map `(p, v) -> (p', v')` is strictly invertible (`p = p' - v'`, `v = v' - g(p)`), so no pre-period tail exists and the first repeated state on each axis must be its initial state `(p0, 0)`. Computed each axis period independently (`Tx = 231614`, `Ty = 144624`, `Tz = 102356`) and took `lcm(Tx, Ty, Tz) = 428576638953552`.

## Verification
- Statement examples verified in `solve.py`:
  - Example 1: energy at 10 steps = `179`, recurrence = `2772`
  - Example 2: energy at 100 steps = `1940`, recurrence = `4686774924`
- Live run (`python3 aoc/2019/day12/solve.py ~/workspace/aoc2019/day12_input.txt`):
  - `P1: 7179` -> AoC server: "That's the right answer! You are one gold star closer to rescuing Santa."
  - `P2: 428576638953552` -> AoC server: "That's the right answer! You are one gold star closer to rescuing Santa. You have completed Day 12!"
