# AoC 2019 Day 11: Space Police — Receipt

## Answers (server-confirmed)
- Part 1 (panels painted at least once, start on black): **2088**
- Part 2 (registration identifier, start on white): **URCAFLCP**

## Substrate
- Input: 2026 bytes, 632 Intcode integers.
- Self-contained generator Intcode VM (sparse dict memory, relative base, per-position mode parsing upfront) with mutable `input_box` for opcode 3 and `yield` for opcode 4.
- Robot loop reads `(paint, turn)` pairs, updates panel color and painted set, rotates left (`-1`) on `0` or right (`+1`) on `1`, steps forward, and refreshes `input_box['v']`.
- Statement 7-step example verified (`len(painted) == 6`, `(0,0)==0`, `(1,-1)==1`).
- P2 renders a 39x6 bitmap (8 glyphs of width 4 separated by 1 blank column), decoded via exact 4x6 template matching to `URCAFLCP`:
```
#  # ###   ##   ##  #### #     ##  ### 
#  # #  # #  # #  # #    #    #  # #  #
#  # #  # #    #  # ###  #    #    #  #
#  # ###  #    #### #    #    #    ### 
#  # # #  #  # #  # #    #    #  # #   
 ##  #  #  ##  #  # #    ####  ##  #   
```

## Wrong Submissions & Lessons
- **P1 wrong attempt (`6065`, too high):** two initial bugs — Intcode parameter modes consumed by call order instead of fixed parameter index, and left turn `0` mapped to `+0` instead of `-1`. Fixed both → `2088` server-confirmed.
- **P2 wrong attempt (`UROAFLOP`):** misread open-right `C` glyphs at positions 2 and 6 as `O` by eyeballing. Exact 4x6 bitmap inspection/template match caught both `C`s → `URCAFLCP` server-confirmed.

## Running Tally
Days 1–11 complete: **22 stars** for 2019. Commits: D1 `689ed60`, D2 `80490f0`, D3 `03367f7`, D4 `3bf0a6b`, D5 `34da811`, D6 `79867e5`, D7 `91df0b8`, D8 `9b6f8c9`, D9 `9563cc6`, D10 `1c974ca`, D11 (this).
