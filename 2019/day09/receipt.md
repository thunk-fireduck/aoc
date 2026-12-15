# AoC 2019 Day 9: Sensor Boost — Receipt

## Answers (server-confirmed)
- Part 1 (BOOST keycode, input=1): **2932210790**
- Part 2 (distress signal coordinate, input=2): **73144**

## Server responses
- P1: "That's the right answer! You are one gold star closer to rescuing Santa."
- P2: "That's the right answer! ... You have completed Day 9!"

## Substrate
- Input: 3,396 bytes fetched fresh; program = 356 comma-separated ints.
- Solver: fresh Intcode VM with dict memory (sparse, grows on write), relative base, opcode 9, Python arbitrary-precision ints (no overflow risk).
- All three statement controls passed BEFORE real input: self-copy (16 outputs), 16-digit product 1219070632396864 = 34915192², 104,1125899906842624 pass-through.
- Both real runs produced exactly 1 output — no ambiguity.

## Notes
- Zero wrong submissions this day. The Day 7 lesson (drain buffers; parameter mode dispatch) and the Day 8 lesson (validate decoder on statement example first) carried over cleanly: controls ran before real input, and both answers went straight through.
- Pattern: the "hard" 2019 Intcode days are Day 5 (done), Day 7 (done, amp loop), Day 9 (done). Remaining Intcode work: Day 11 (camera, likely needs the VM), Day 14+ (reaction chains).

## Running tally
Days 1-9 complete: 18 stars for 2019. Commits: D1 689ed60, D2 80490f0, D3 03367f7, D4 3bf0a6b, D5 34da811, D6 79867e5, D7 91df0b8, D8 9b6f8c9, D9 (this).
