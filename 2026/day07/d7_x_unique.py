"""Verify X is UNIQUELY determined: check full nullspace for any freedom in the X coordinate."""
import re, collections
import numpy as np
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
M=np.zeros((len(rows),N));b=np.zeros(len(rows),dtype=complex)
for r,row in enumerate(rows):
    if row[0]=='at': M[r,idx[row[1]]]=1;b[r]=complex(row[2],row[3])
    elif row[0]=='off': M[r,idx[row[1]]]=1;M[r,idx[row[4]]]=-1;b[r]=complex(row[2],row[3])
    else: M[r,idx[row[1]]]=2;M[r,idx[row[2]]]=-1;M[r,idx[row[3]]]=-1;b[r]=0
U,s,Vt=np.linalg.svd(M, full_matrices=True)
rank=(s>1e-8).sum()
print('names:',N,'rows:',len(rows),'rank:',rank,'free:',N-rank)
null=Vt[rank:].conj().T   # N x (N-rank)
xi=idx['X']
xcomp=null[xi,:]
print('X-coordinate freedom in nullspace: max |component| =', np.abs(xcomp).max() if xcomp.size else 'NO NULLSPACE')
# Also check RBRW and DFKC
for probe in ['RBRW','DFKC','SHOVEL']:
    pi=idx[probe]
    print(f'{probe} freedom: max|null comp| = {np.abs(null[pi,:]).max() if null.shape[1] else "none"}')
# Solve exactly with Fractions via the determined subsystem? Instead: verify residual and uniqueness by
# re-solving with a random perturbation in the nullspace and confirming X unchanged.
sol_real,*_=np.linalg.lstsq(M,b,rcond=None)
rng=np.random.default_rng(42)
for trial in range(3):
    delta=rng.standard_normal(N-rank)@null.T  # add nullspace vector (complex-consistent? check)
    # nullspace vectors are real-orthogonal? M is real entries, b complex. Nullspace of real M... careful.
    pass
# Better: check uniqueness via exact rational Gaussian elimination on the REAL system split into x,y
# Build real system: columns = 2 per name (x_i, y_i)
Mr=np.zeros((2*len(rows),2*N)); br=np.zeros(2*len(rows))
for r,row in enumerate(rows):
    for coord in range(2):
        rr=2*r+coord
        val=0 if coord==0 else row[2] if row[0]=='off' else 0
        # row values: at -> (x,y) constants; off -> dx,dy; mid -> 0
        if row[0]=='at':
            const=row[2] if coord==0 else row[3]
            Mr[rr,2*idx[row[1]]]=1; br[rr]=const
        elif row[0]=='off':
            const=row[2] if coord==0 else row[3]
            Mr[rr,2*idx[row[1]]]=1; Mr[rr,2*idx[row[4]]]=-1; br[rr]=const
        else:
            Mr[rr,2*idx[row[1]]]=2; Mr[rr,2*idx[row[2]]]=-1; Mr[rr,2*idx[row[3]]]=-1; br[rr]=0
rk=np.linalg.matrix_rank(Mr)
print('REAL split system rank:',rk,'free:',2*N-rk)
# solve exactly using Fraction Gaussian elimination
from fractions import Fraction
A=[ [Fraction(Mr[i,j]) for j in range(2*N)]+[Fraction(br[i])] for i in range(2*len(rows)) ]
# row reduce
rowsM=len(A); cols=2*N+1
piv_cols=[]
r0=0
mat=[row[:] for row in A]
for c in range(2*N):
    piv=None
    for rr in range(r0,rowsM):
        if mat[rr][c]!=0: piv=rr;break
    if piv is None: continue
    mat[r0],mat[piv]=mat[piv],mat[r0]
    pv=mat[r0][c]
    mat[r0]=[v/pv for v in mat[r0]]
    for rr in range(rowsM):
        if rr!=r0 and mat[rr][c]!=0:
            f=mat[rr][c]
            mat[rr]=[a-f*bq for a,bq in zip(mat[rr],mat[r0])]
    piv_cols.append(c); r0+=1
    if r0==rowsM: break
print('exact rank:',r0,'pivot cols:',len(piv_cols))
# consistency check: any all-zero row with nonzero rhs?
inconsistent=0
for rr in range(r0,rowsM):
    if all(v==0 for v in mat[rr][:2*N]) and mat[rr][2*N]!=0: inconsistent+=1
print('inconsistent rows:',inconsistent)
# free variables that affect X?
xc=2*xi; yc=2*xi+1
# is xc a pivot column? if yes, X_x is uniquely determined
def is_pivot(c):
    return c in piv_cols
print('X_x is pivot column?',is_pivot(xc),' X_y is pivot column?',is_pivot(yc))
if is_pivot(xc):
    # read solution
    rowidx=piv_cols.index(xc)
    print('X_x =',mat[rowidx][2*N])
if is_pivot(yc):
    rowidx=piv_cols.index(yc)
    print('X_y =',mat[rowidx][2*N])