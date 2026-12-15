#!/usr/bin/env python3
"""Independent cross-checks for D22.
Route A (submitted P2): scalar affine composition, mod N2=119315717514047.
Route B: numpy object-dtype 2x2 matrix power [[a,b],[0,1]]^TOT mod N2.
Route C (P1): scalar affine mod 10007, single application vs direct simulation."""
import numpy as np
from d22 import parse, apply_ops

N2  = 119315717514047
TOT = 101741582076661
ops = parse('day22_input.txt')

# --- P1 cross-check: affine mod 10007 vs direct sim ---
def build_map(ops, n):
    A, B = 1, 0
    for kind, arg in ops:
        if kind == 'deal':       fa, fb = n-1, n-1
        elif kind == 'cut':      fa, fb = 1, (-arg) % n
        elif kind == 'increment':fa, fb = arg % n, 0
        A, B = fa*A % n, (fa*B + fb) % n
    return A, B
A, B = build_map(ops, 10007)
print("P1 affine: position of card 2019 =", (A*2019+B) % 10007)
sim = apply_ops(list(range(10007)), ops)
print("P1 direct: position of card 2019 =", sim.index(2019))
assert sim.index(2019) == (A*2019+B) % 10007

# --- P2 route A: scalar ---
A2, B2 = build_map(ops, N2)
def compose(f, g, n): return (g[0]*f[0] % n, (g[0]*f[1] + g[1]) % n)
def power(f, e, n):
    R=(1,0); base=f
    while e:
        if e&1: R=compose(base,R,n)
        base=compose(base,base,n); e>>=1
    return R
R = power((A2,B2), TOT, N2)
ansA = (2020 - R[1]) * pow(R[0], -1, N2) % N2

# --- P2 route B: numpy object matrix power ---
M = np.array([[A2, B2],[0,1]], dtype=object) % N2
# own binary exponentiation: numpy's matrix_power is O(e) on object dtype (probe-verified)
Mp = np.eye(2, dtype=object) % N2
base = M; e = TOT
while e:
    if e & 1: Mp = Mp @ base % N2
    base = base @ base % N2; e >>= 1
# Mp acts on column vector [p,1]^T : f^TOT(p) = Mp[0,0]*p + Mp[0,1]
assert int(Mp[0,0]) == R[0] and int(Mp[0,1]) == R[1], "matrix route != scalar route"
ansB = (2020 - int(Mp[0,1])) * pow(int(Mp[0,0]), -1, N2) % N2
print("P2 route A (scalar):     ", ansA)
print("P2 route B (numpy mat):  ", ansB)
assert ansA == ansB
print("CROSS-CHECK OK:", ansA)
