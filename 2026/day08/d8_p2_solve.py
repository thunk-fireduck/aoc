import math

def extend_naive(seed, target_len):
    s = seed
    n = 1
    while len(s) < target_len:
        s += s[n-1:2*n-1][::-1]
        n += 1
    return s

def char_at(seed, q):
    """1-indexed position q -> char, via block descent.
    After k steps length = len(seed) + k(k+1)/2. Block k (step k) appends
    reverse(source window s[k-1:2k-1]) occupying positions
    L = len(seed)+k(k-1)/2 + 1 .. L+k. Block[off] = source_pos(2k-1-off) 1-indexed.
    """
    ls = len(seed)
    while q > ls:
        # find k: q in [ls + k(k-1)/2 + 1, ls + k(k+1)/2]
        # k(k-1)/2 < q-ls-1+1 ... solve k(k+1)/2 >= q-ls
        m = q - ls  # need smallest k with k(k+1)/2 >= m and k(k-1)/2 < m
        k = int(math.ceil((-1 + math.sqrt(1 + 8*m)) / 2))
        # guard float issues
        while k*(k-1)//2 >= m: k -= 1
        while k*(k+1)//2 < m: k += 1
        assert k*(k-1)//2 < m <= k*(k+1)//2
        off = (q - 1) - (ls + k*(k-1)//2)  # 0-indexed offset in block
        q = 2*k - 1 - off  # 1-indexed source position
    return seed[q-1]

def password(seed, start, length):
    return ''.join(char_at(seed, start + i) for i in range(length))

# --- validation 1: naive vs descent on example seed, positions 1..2000 ---
seed = 'abcde'
naive = extend_naive(seed, 2000)
for q in [1, 5, 8, 9, 60, 67, 100, 999, 2000, 1529]:
    assert char_at(seed, q) == naive[q-1], f'mismatch at {q}'
# random spot checks
import random
random.seed(1)
for _ in range(200):
    q = random.randint(1, 2000)
    assert char_at(seed, q) == naive[q-1], f'random mismatch at {q}'
print('descent vs naive: PASS (210 checks)')

# --- validation 2: example P2 answer edebcaac at position 100000000000060 ---
ex = 'abcde'
got = password(ex, 100000000000060, 8)
print('example P2 via descent:', got, 'expected edebcaac', 'PASS' if got=='edebcaac' else 'FAIL')
assert got == 'edebcaac'

# --- my input ---
lines = [l.strip() for l in open('day8_input.txt') if l.strip()]
seed=ps=pl=None
for l in lines:
    k,v = l.split(':',1); v=v.strip()
    if k=='Seed': seed=v
    elif k=='Password start': ps=int(v)
    elif k=='Password length': pl=int(v)
print(f'seed={seed} start={ps} length={pl}')
pw = password(seed, ps + 100000000000000, pl)
print('P2 password:', pw)