#!/usr/bin/env python3
"""AoC 2019 Day 16: Flawed Frequency Transmission."""
import sys
import numpy as np


def fft_phase100(digits, phases=100):
    """digits: 1-D int array of 0..9. Returns array after `phases` of FFT.

    Coefficient for output k, input j is base[((j+1)//(k+1)) % 4] with
    base = [0,1,0,-1] (the 'skip the very first value once' rule folded in).
    """
    n = len(digits)
    j = np.arange(n)
    k = np.arange(n).reshape(-1, 1)
    base = np.array([0, 1, 0, -1])
    # C[k, j] = base[((j+1)//(k+1)) % 4]
    C = base[((j.reshape(-1, 1) + 1) // (k.reshape(1, -1) + 1)) % 4].astype(np.int64)
    cur = digits.astype(np.int64)
    for _ in range(phases):
        cur = np.abs(cur @ C) % 10
    return cur


def main():
    digits = np.array([int(c) for c in open(sys.argv[1]).read().strip()])
    out = fft_phase100(digits)
    print("P1:", "".join(map(str, out[:8])))


if __name__ == "__main__":
    main()
