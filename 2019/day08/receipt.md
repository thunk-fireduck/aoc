# AoC 2019 Day 8: Space Image Format — Receipt

## Answers (server-confirmed)
- Part 1: **2975** — layer with fewest 0s (100 layers of 150 px, 25x6 image); on that layer (#1s × #2s).
- Part 2: **EHRUE** — per-pixel first-non-transparent layer decode renders block letters.

## Server responses
- P1: "That's the right answer! You are one gold star closer to rescuing Santa."
- P2: "That's the right answer! ... You have completed Day 8!"

## Substrate
- Input: 15,000 digits fetched fresh to `day8_input.txt` (all digits, verified).
- Solver: `solve.py` — W/H read off fetched statement (25x6, confirmed on page).
- P2 decoder validated against statement's worked example (0222112222120000 -> 01/10) BEFORE applying to real input.

## Root cause of the one wrong submission
First glyph extraction split columns at blank columns with an off-by-one (slices `5*g..5*g+5` grabbed 5-wide windows including separator, shifting reads). Re-extraction with correct 4-wide glyph windows (glyph cells at cols 0-3, 5-8, 10-13, 15-18, 20-23) gave EHRUE; the misread "SHRUS" was rejected by the server. Lesson: when glyph reading disagrees with a plausible expected answer shape, re-slice from the blank-column boundaries programmatically rather than eyeballing — and validate the decoder on the statement's own example first (which I did; the failure was in the *slicing*, not the decoding).

## Running tally
Days 1-8 complete: 16 stars for 2019. Commits: D1 689ed60, D2 80490f0, D3 03367f7, D4 3bf0a6b, D5 34da811, D6 79867e5, D7 91df0b8, D8 (this).
