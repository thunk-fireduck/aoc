# AoC 2019 Day 13: Care Package — Receipt

## Answers (Server-Confirmed)
- **Part 1:** `286` (block tiles on screen when initial game exits)
- **Part 2:** `14538` (final score after breaking all blocks)

## Method
- Self-contained Intcode VM (`defaultdict(int)` memory, modes 0/1/2, generator output + `input_fn` callback on opcode 3).
- **Part 1:** Collect `(x, y, tile_id)` triples from output until halt, store in `screen[(x, y)]`, count entries with `tile_id == 2` (`286` blocks on a 37x24 arcade screen).
- **Part 2:** Patch `prog[0] = 2`, track `ball_x` (tile 4), `paddle_x` (tile 3), and segment display score (`x == -1, y == 0`). On every joystick request, steer paddle toward `ball_x` (`sign(ball_x - paddle_x)`). All 286 blocks cleared in `6214` frames (`remaining_blocks == 0` asserted).

## Verification
- Live run (`python3 aoc/2019/day13/solve.py ~/workspace/aoc2019/day13_input.txt`):
  - `P1: 286` -> AoC server: "That's the right answer! You are one gold star closer to rescuing Santa."
  - `P2: 14538` -> AoC server: "That's the right answer! You are one gold star closer to rescuing Santa. You have completed Day 13!"
