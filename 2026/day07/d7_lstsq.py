"""Least-squares solve for X in its component; check rank deficiency and the answer."""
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

# names in X's component: BFS over graph from X
adj=collections.defaultdict(set)
for r in rows:
    if r[0]=='off': adj[r[1]].add(r[4]); adj[r[4]].add(r[1])
    elif r[0]=='mid': adj[r[1]].add(r[2]); adj[r[2]].add(r[1]); adj[r[1]].add(r[3]); adj[r[3]].add(r[1])
seen={'X'};stack=['X']
while stack:
    n=stack.pop()
    for nb in adj[n]:
        if nb not in seen: seen.add(nb); stack.append(nb)
names=sorted(seen)
idx={n:i for i,n in enumerate(names)}
M=np.zeros((len(rows),len(names)),dtype=float); b=np.zeros(len(rows),dtype=complex)
for r,(row) in enumerate(rows):
    if row[0]=='at':
        M[r,idx[row[1]]]=1; b[r]=complex(row[2],row[3])
    elif row[0]=='off':
        M[r,idx[row[1]]]=1; M[r,idx[row[4]]]=-1; b[r]=complex(row[2],row[3])
    else:
        M[r,idx[row[1]]]=2; M[r,idx[row[2]]]=-1; M[r,idx[row[3]]]=-1; b[r]=0
print('rows:',len(rows),'names:',len(names))
rank=np.linalg.matrix_rank(M)
print('rank:',rank,'deficiency (free params):',len(names)-rank)
# least squares with minimum-norm; X and DFKC are gauge-free -> will be 0
sol,res,rk,sv=np.linalg.lstsq(M,b,rcond=None)
print('lstsq X:',sol[idx['X']],' RBRW:',sol[idx['RBRW']],' DFKC:',sol[idx['DFKC']])
# consistency: how well does lstsq fit? residual
resid=b-M@sol
print('max residual:',np.abs(resid).max())
# The underdetermined part: which columns are free? Use SVD nullspace
U,s,Vt=np.linalg.svd(M)
null=Vt[len(s):].T if len(s)<len(names) else None
print('nullspace dim (free coords):',len(names)-len(s) if null is not None else 0)