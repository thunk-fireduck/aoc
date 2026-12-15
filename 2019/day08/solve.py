#!/usr/bin/env python3
"""AoC 2019 Day 8: Space Image Format."""
import sys

def main():
    data = open(sys.argv[1]).read().strip()
    digits = [int(c) for c in data]
    W, H = 25, 6
    per_layer = W * H
    n_layers = len(digits) // per_layer
    assert len(digits) % per_layer == 0
    layers = [digits[i*per_layer:(i+1)*per_layer] for i in range(n_layers)]
    print(f"n_layers={n_layers}, layer size={per_layer}")

    # Part 1: layer with fewest 0s; answer = (#1s)*(#2s) on that layer
    best = None
    for i, L in enumerate(layers):
        z = L.count(0); o = L.count(1); t = L.count(2)
        if best is None or z < best[1]:
            best = (i, z, o, t)
    i, z, o, t = best
    print(f"P1: layer {i} has {z} zeros -> answer {o*t}")

    # Part 2: decode: for each pixel, first layer that is not transparent (2)
    img = []
    for p in range(per_layer):
        v = None
        for L in layers:
            if L[p] != 2:
                v = L[p]; break
        img.append(v if v is not None else 2)
    # render with block chars
    print("P2 image:")
    for r in range(H):
        row = img[r*W:(r+1)*W]
        print(''.join('#' if v == 1 else ' ' if v == 0 else '?' for v in row))

if __name__ == "__main__":
    main()
