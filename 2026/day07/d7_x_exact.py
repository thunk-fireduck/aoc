"""Exact rational least-squares / full-rank check for X, using Fraction Gaussian elimination done RIGHT.

The prior d7_x_unique.py had an elimination bug (counted 'inconsistent rows' including pivot-free
duplicate rows incorrectly and reported free:978). This version does textbook exact RREF with a
pivoted reduced row echelon form, then reads off X's coordinate columns directly.
"""
import re
from fractions import Fraction
lines=[l for l in open('day7_input.txt').read().splitlines() if l.strip()]
re_at=re.compile(r'^([A-Z]+) is at (-?\d+),(-?\d+)$')
re_off=re.compile(r'^([A-Z]+) is ([+-]?-?\d+),([+-]?-?\d+) from ([A-Z]+)$')
re_mid=re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')
rows=[]
for ln in lines:
    m=re_at.match(ln)
    if m: rows.append(('at',m.group(1),int(m.group(2)),int(m.group(3)))); continue
    m=re_off.match(ln)
    if m: rows.append(('off',m.group(1),int(m.group(2)),int(m.group(3)),m.group(4))); continue
    m=re_mid.match(ln)
    if m: rows.append(('mid',m.group(1),m.group(2),m.group(3))); continue

names=sorted({n for r in rows for n in ([r[1]] if r[0]=='at' else [r[1],r[4]] if r[0]=='off' else [r[1],r[2],r[3]])})
idx={n:i for i,n in enumerate(names)}
N=len(names)
# Unknowns: for each name, x_i and y_i. But coordinates are INTEGERS. We solve over Q.
# Each row is a constraint on 2 unknowns (x_i,y_i) -> 2 scalar equations, but they decouple (x eqns only involve x-unknowns).
# Build x-system and y-system separately (fully decoupled!).
def build(coord):
    A=[]; b=[]
    for row in rows:
        eq=[Fraction(0)]*(2*N); 
        if row[0]=='at':
            eq[2*idx[row[1]]+coord]=1; rhs=row[2] if coord==0 else row[3]
        elif row[0]=='off':
            eq[2*idx[row[1]]+coord]=1; eq[2*idx[row[4]]+coord]=-1; rhs=row[2] if coord==0 else row[3]
        else:  # mid: 2*z = p + q
            eq[2*idx[row[1]]+coord]=2; eq[2*idx[row[2]]+coord]=-1; eq[2*idx[row[3]]+coord]=-1; rhs=0
        A.append(eq); b.append(Fraction(rhs))
    return A,b

def rref_solve(A,b):
    m=len(A); n=len(A[0])
    M=[row[:]+[b[i]] for i,row in enumerate(A)]
    piv_cols=[]; r=0
    for c in range(n):
        piv=None
        for rr in range(r,m):
            if M[rr][c]!=0: piv=rr;break
        if piv is None: continue
        M[r],M[piv]=M[piv],M[r]
        pv=M[r][c]
        M[r]=[v/pv for v in M[r]]
        for rr in range(m):
            if rr!=r and M[rr][c]!=0:
                f=M[rr][c]
                M[rr]=[a-f*bb for a,bb in zip(M[rr],M[r])]
        piv_cols.append(c); r+=1
    # consistency
    for rr in range(r,m):
        if all(v==0 for v in M[rr][:n]) and M[rr][n]!=0:
            return None, None, r  # inconsistent
    # particular solution (free vars = 0)
    sol=[Fraction(0)]*n
    for i,c in enumerate(piv_cols):
        sol[c]=M[i][n]
    return sol, piv_cols, r

for coord,axis in [(0,'x'),(1,'y')]:
    A,b=build(coord)
    sol,piv,rk=rref_solve(A,b)
    if sol is None:
        print(f'{axis}: INCONSISTENT'); continue
    xi=idx['X']; c=2*xi+coord
    print(f'{axis}: rank={rk} of {N} unknowns; X_{axis} is pivot col? {c in piv_cols}', end='')
    if c in piv_cols:
        # read exact value; it's a single pivot equation: x_X = rhs - sum(other pivot terms). But other x-cols in same eq may be free.
        rowi=piv.index(c)
        val=M_val=sol[c]
        # sol[c] already accounts for free=0; but is X free along nullspace? X_pivot means determined given pivot choice.
        print(f'  X_{axis} = {val} = {float(val)}')
    else:
        print(f'  X_{axis} is FREE (underdetermined)')