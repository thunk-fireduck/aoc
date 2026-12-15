#!/usr/bin/env python3
"""D22 P2: N=119315717514047 cards, shuffle applied 101741582076661 times.
Each op is affine on positions: p -> a*p+b (mod N). Compose all ops -> f.
f^total via binary exponentiation. Answer: card at position 2020 = f^total^{-1}(2020)."""
from d22 import parse

N   = 119315717514047   # P2 deck size
TOT = 101741582076661    # shuffle count

def build_map(ops, n):
    A, B = 1, 0
    for kind, arg in ops:
        if kind == 'deal':       fa, fb = n-1, n-1      # p -> -p-1
        elif kind == 'cut':      fa, fb = 1, (-arg) % n # p -> p-n
        elif kind == 'increment':fa, fb = arg % n, 0    # p -> n*p
        A, B = fa*A % n, (fa*B + fb) % n
    return A, B

def compose(f, g, n):  # g∘f : apply f then g
    return (g[0]*f[0] % n, (g[0]*f[1] + g[1]) % n)

def power_affine(f, e, n):
    R = (1, 0); base = f
    while e:
        if e & 1: R = compose(base, R, n)
        base = compose(base, base, n); e >>= 1
    return R

def selftest():
    # 1) page example 2 (N=10) via full pipeline + exponentiation vs direct sim
    from d22 import apply_ops, parse_lines
    ops = parse_lines("cut 6\ndeal with increment 7\ndeal into new stack")
    A, B = build_map(ops, 10)
    # position map: card c ends at A*c+B; page result list[q]=card => inverse
    aff = [(A*c+B) % 10 for c in range(10)]
    sim = apply_ops(list(range(10)), ops)
    assert all(sim[aff[c]] == c for c in range(10)), "position map != sim"
    # 2) exponentiation: f^3 on N=10 equals applying sim 3 times
    f3 = power_affine((A,B), 3, 10)
    deck = list(range(10))
    for _ in range(3): deck = apply_ops(deck, ops)
    # deck[q] = card; card c ends at f3(c) => deck[f3(c)] == c
    m = [(f3[0]*c + f3[1]) % 10 for c in range(10)]
    assert all(deck[m[c]] == c for c in range(10)), "f^3 mismatch"
    # 3) all increments in real input coprime with N?
    ops_real = parse('day22_input.txt')
    bad = [(k,a) for k,a in ops_real if k=='increment' and __import__('math').gcd(a, N) != 1]
    print("selftest OK; non-coprime increments with N:", bad)

def main():
    selftest()
    ops = parse('day22_input.txt')
    A, B = build_map(ops, N)
    print("single shuffle map: a=%d b=%d" % (A, B))
    R = power_affine((A, B), TOT, N)
    print("f^TOT map: a=%d b=%d" % R)
    g = __import__('math').gcd(R[0], N)
    print("gcd(a,TOT-map, N) =", g)
    inv = pow(R[0], -1, N)
    ans = (2020 - R[1]) * inv % N
    print("P2 ANSWER (card at position 2020):", ans)

if __name__ == '__main__':
    main()
