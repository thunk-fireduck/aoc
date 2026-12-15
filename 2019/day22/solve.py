#!/usr/bin/env python3
"""AoC 2019 D22 Slam Shuffle. All ops are permutations of positions; simulate directly.
Self-test: the four 10-card examples from the page."""
import sys

def deal_into_new_stack(deck):
    deck.reverse()

def cut(deck, n):
    n %= len(deck)
    if n:
        deck[:] = deck[n:] + deck[:n]

def deal_with_increment(deck, n):
    out = [None] * len(deck)
    pos = 0
    for i, card in enumerate(deck):
        out[pos] = card
        pos = (pos + n) % len(deck)
    deck[:] = out

def apply_ops(deck, ops):
    for op in ops:
        kind, arg = op
        if kind == 'deal':
            deal_into_new_stack(deck)
        elif kind == 'cut':
            cut(deck, arg)
        elif kind == 'increment':
            deal_with_increment(deck, arg)
    return deck

def parse(path):
    ops = []
    for line in open(path):
        line = line.strip()
        if not line: continue
        if line == 'deal into new stack':
            ops.append(('deal', None))
        elif line.startswith('cut'):
            ops.append(('cut', int(line.split()[1])))
        elif line.startswith('deal with increment'):
            ops.append(('increment', int(line.split()[-1])))
        else:
            raise ValueError(line)
    return ops

def selftest():
    cases = [
        ("deal with increment 7\ndeal into new stack\ndeal into new stack",
         [0, 3, 6, 9, 2, 5, 8, 1, 4, 7]),
        ("cut 6\ndeal with increment 7\ndeal into new stack",
         [3, 0, 7, 4, 1, 8, 5, 2, 9, 6]),
        ("deal with increment 7\ndeal with increment 9\ncut -2",
         [6, 3, 0, 7, 4, 1, 8, 5, 2, 9]),
        ("deal into new stack\ncut -2\ndeal with increment 7\ncut 8\ncut -4\n"
         "deal with increment 7\ncut 3\ndeal with increment 9\ndeal with increment 3\ncut -1",
         [9, 2, 5, 8, 1, 4, 7, 0, 3, 6]),
    ]
    for src, want in cases:
        ops = parse_lines(src)
        got = apply_ops(list(range(10)), ops)
        assert got == want, f"MISMATCH: got {got} want {want}\n{src}"
    print("SELFTEST OK (4/4)")

def parse_lines(text):
    ops = []
    for line in text.strip().splitlines():
        line = line.strip()
        if line == 'deal into new stack':
            ops.append(('deal', None))
        elif line.startswith('cut'):
            ops.append(('cut', int(line.split()[1])))
        elif line.startswith('deal with increment'):
            ops.append(('increment', int(line.split()[-1])))
        else:
            raise ValueError(line)
    return ops

if __name__ == '__main__':
    selftest()
    ops = parse('day22_input.txt')
    deck = apply_ops(list(range(10007)), ops)
    # position of card 2019:
    print("P1 position of card 2019:", deck.index(2019))