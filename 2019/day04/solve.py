#!/usr/bin/env python3
"""AoC 2019 Day 4: Secure Container.

P1 criteria (per fetched statement): six-digit number in input range;
digits never decrease left-to-right; at least two adjacent digits equal.
Statement examples: 111111 passes; 223450 fails; 123789 fails.
P2 semantics: fetched from statement after P1 confirmation (no recall).
"""
import sys

def digits(n):
    return list(str(n))

def never_decrease(d):
    return all(d[i] <= d[i + 1] for i in range(len(d) - 1))

def has_double_p1(d):
    return any(d[i] == d[i + 1] for i in range(len(d) - 1))

def has_exact_double(d):
    """P2: at least one run of EXACTLY length 2 of equal digits.
    Statement examples: 112233 passes, 123444 fails, 111122 passes."""
    i = 0
    while i < len(d):
        j = i
        while j < len(d) and d[j] == d[i]:
            j += 1
        if j - i == 2:
            return True
        i = j
    return False

def main():
    lo, hi = [int(x) for x in open(sys.argv[1] if len(sys.argv) > 1 else "day4_input.txt").read().strip().split("-")]
    assert lo < hi
    # statement controls
    assert never_decrease(digits(111111)) and has_double_p1(digits(111111))
    assert not has_double_p1(digits(123789))
    assert has_exact_double(digits(112233))
    assert not has_exact_double(digits(123444))
    assert has_exact_double(digits(111122))
    assert not never_decrease(digits(223450))
    print("controls: PASS (3 statement examples)")
    count = 0
    count_p2 = 0
    for n in range(lo, hi + 1):
        d = digits(n)
        if never_decrease(d):
            if has_double_p1(d):
                count += 1
            if has_exact_double(d):
                count_p2 += 1
    print(f"P1 passwords: {count}")
    print(f"P2 passwords: {count_p2}")

if __name__ == "__main__":
    main()