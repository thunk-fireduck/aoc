#!/usr/bin/env python3
"""AoC 2019 Day 14: Space Stoichiometry."""
import sys
from collections import defaultdict


def parse_reactions(text):
    reactions = {}
    for line in text.strip().splitlines():
        left, right = line.split("=>")
        inputs = {}
        for tok in left.split(","):
            amt, chem = tok.strip().split()
            inputs[chem] = int(amt)
        amt, chem = right.strip().split()
        reactions[chem] = (int(amt), inputs)
    return reactions


def icceil(w, n):
    return -(-w // n)


def ore_for_fuel(reactions, fuel):
    # Fixed point: accumulate total demand per chemical; each pass, every
    # chemical demand implies ceil(need/out) runs whose inputs grow demands.
    need = defaultdict(int)
    need["FUEL"] = fuel
    runs = defaultdict(int)
    while True:
        changed = False
        for chem, w in list(need.items()):
            if chem == "ORE" or w == 0:
                continue
            out_amt, inputs = reactions[chem]
            r = icceil(w, out_amt)
            if r > runs[chem]:
                delta = r - runs[chem]
                runs[chem] = r
                changed = True
                for in_chem, in_amt in inputs.items():
                    need[in_chem] += in_amt * delta
        if not changed:
            break
    # ORE is consumed as a raw input, never produced: its "need" is the answer.
    return need["ORE"]


def main():
    text = open(sys.argv[1]).read()
    reactions = parse_reactions(text)
    p1 = ore_for_fuel(reactions, 1)
    print(f"P1: {p1}")

    lo, hi = 1, 1
    while ore_for_fuel(reactions, hi) < 10**12:
        lo = hi
        hi *= 2
    while lo + 1 < hi:
        mid = (lo + hi) // 2
        if ore_for_fuel(reactions, mid) <= 10**12:
            lo = mid
        else:
            hi = mid
    print(f"P2: {lo}")


if __name__ == "__main__":
    main()
