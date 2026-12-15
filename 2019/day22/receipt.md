# AoC 2019 Day 22 — Slam Shuffle

- P1 = 7395 (position of card 2019 in a 10007-card deck after 100 shuffle ops)
- P2 = 32376123569821 (card at position 2020 in an 119315717514047-card deck after 101741582076661 shuffles)

## Method
Each shuffle op is affine on positions: deal→p↦-p-1, cut n→p↦p-n, increment n→p↦n·p (mod N).
Compose all 100 ops into one map f=(a,b), then binary-exponentiate f to the power TOT.
Solve f^TOT(x)=2020 by inverting a mod N. N=119315717514047 is prime so all increments are invertible.

## Verification (two independent routes agree)
- Route A: scalar affine composition + pow(a,-1,N).
- Route B: numpy object-dtype 2x2 matrices [[a,b],[0,1]], own binary exponentiation.
- d22.py selftest reproduces all 4 ten-card page examples; d22_verify.py asserts P1 affine==direct-sim and P2 routeA==routeB.

## Lessons
- numpy's linalg.matrix_power on object dtype is O(exponent), NOT O(log exponent) — probe showed 10^7 exponent = 5 s, so TOT (2^47) would hang forever. Hand-rolled binary exponentiation is instant. Measure before trusting a library primitive on exotic dtypes.
- Operator precedence: `a*c + b % n` binds `%` first. Junk assert lines rot; delete them.
- gcd check: increments must be coprime with N for the inverse to exist; assert it, don't assume it (the 10-card toy deck FAILS for increment 18 since gcd(18,10)=2 — that's a deck-size property, not a bug).
