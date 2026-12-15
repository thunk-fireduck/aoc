# AoC 2019 Day 16: Flawed Frequency Transmission — Receipt

## Answers (server-confirmed)
- **P1: 44098263** — "That's the right answer! You are one gold star closer..."
- **P2: 12482168** — "You have completed Day 16!"

## P1 method
Full matrix formulation, verified against all four puzzle-text examples
(12345678 x4 phases = 01029498, plus the three 100-phase examples) before
touching the real input:

    C[k, j] = base[((j+1) // (k+1)) % 4],  base = [0, 1, 0, -1]
    phase:   out = |in @ C| % 10   (abs then mod — negative sums must not
                                     leak into Python/numpy mod semantics)

650 digits x 100 phases in <1s. The matrix index was built row-first
(k rows, j cols); a transposed first draft was caught instantly by the
example vectors, which is exactly what they are for.

## P2 method (the interesting part)
Input repeated 10000x -> N = 6,500,000 digits. Offset = first 7 digits =
5970221 > N/2. For every output position k > N/2 the FFT coefficient mask
is exactly [0]*(k+1) + [1]*(N-k-1) — constant across all 100 phases — so
the whole phase map collapses to a single recurrence:

    out[i] = (sum_{j>=i} out[j]) mod 10,  iterated 100 times
    (implemented as reversed cumulative sum mod 10 per phase)

Verified against BOTH puzzle P2 examples (84462026, 53553731) before
computing the real answer. 100 reversed cumsums over 6.5M int64s: <2s.

## What wasted five cycles (honesty section)
Three wrong "structural shortcuts" were asserted confidently before any
test ran: (1) out[k] = suffix-sum of the *original digits* (false — the
recurrence applies to the *running* array each phase); (2) off-by-one on
j>k vs j>=k; (3) slicing the 650-digit input with an offset that indexes
the 6.5M-digit repeated signal (empty print). Each time the fix was found
by the failing output, not by the narration. The one durable rule:
**run the puzzle's own examples before declaring anything.** They are free,
authoritative, and they ended the guessing loop immediately.

Also: solve.py was patched via string-replace mid-debug (the habit that
crashed Day 15). It ended up correct — final file verified by re-exec —
but the file should have been rewritten wholesale from the start.

## Runtime
P1: <1s. P2: ~2s (6.5M int64 x 100 cumsums).
