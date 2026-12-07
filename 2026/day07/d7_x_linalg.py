"""Solve for X by least-squares over X's component, checking determinacy first."""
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
adj=collections.defaultdict(set)
for row in rows:
    if row[0]=='off': adj[row[1]].add(row[4]); adj[row[4]].add(row[1])
    elif row[0]=='mid': adj[row[1]].add(row[2]); adj[row[2]].add(row[1]); adj[row[1]].add(row[3]); adj[row[3]].add(row[1])
seen={'X'};st=['X']
while st:
    n=st.pop()
    for nb in adj[n]:
        if nb not in seen: seen.add(nb); st.append(nb)
names=sorted(seen); idx={n:i for i,n in enumerate(names)}
# rows within component
comp_rows=[row for row in rows if idx.get(row[1] if row[0]!='mid' else row[1],0) is not None]
M=np.zeros((len(rows),len(names)));b=np.zeros(len(rows),dtype=complex)
for r,row in enumerate(rows):
    keys=[row[1]]
    if row[0]=='off': keys.append(row[4])
    elif row[0]=='mid': keys=[row[1],row[2],row[3]]
    if not any(k in idx for k in keys): continue
    if row[0]=='at': M[r,idx[row[1]]]=1;b[r]=complex(row[2],row[3])
    elif row[0]=='off': M[r,idx[row[1]]]=1;M[r,idx[row[4]]]=-1;b[r]=complex(row[2],row[3])
    else: M[r,idx[row[1]]]=2;M[r,idx[row[2]]]=-1;M[r,idx[row[3]]]=-1;b[r]=0
rank=np.linalg.matrix_rank(M)
print('component rows used:',len(rows),'names:',len(names),'rank:',rank,'free:',len(names)-rank)
sol,*_=np.linalg.lstsq(M,b,rcond=None)
resid=b-M@sol
print('max residual:',np.abs(resid).max())
print('X =',sol[idx['X']],'-> rounded:',round(sol[idx['X']].real),round(sol[idx['X']].imag))
print('RBRW =',sol[idx['RBRW']],' DFKC =',sol[idx['DFKC']])
# Check: is X determined? If free params > 0, X may be gauge. Test by perturbing nullspace.
U,s,Vt=np.linalg.svd(M)
# nullspace basis
null=Vt[len(s):].conj().T
print('nullspace dim:',null.shape[1] if null.shape[0]>len(s) else 0)
if null.shape[1]>0:
    # does X vary along nullspace? X row of Vt beyond rank
    xrow=Vt[len(s):, idx['X']]
    print('|V_null| projected on X:', np.abs(xrow).max() if len(xrow) else 'X is determined (no null comp)')