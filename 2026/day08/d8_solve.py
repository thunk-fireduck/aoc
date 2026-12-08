import sys

def extend(seed, target_len):
    s = seed
    n = 1
    while len(s) < target_len:
        # step n: take n letters starting at 1-indexed position n (0-indexed n-1),
        # reversed, appended to end
        window = s[n-1:2*n-1]
        s += window[::-1]
        n += 1
    return s

# --- validate against the puzzle's worked example ---
s = extend('abcde', 60 + 8)
assert s.startswith('abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc'), 'example mismatch prefix'
assert s[60-1:60-1+8] == 'dceacbed', f"example mismatch: got {s[60-1:60+7]}"
print('example validation: PASS')

# --- solve my input ---
lines = [l.strip() for l in open('day8_input.txt') if l.strip()]
seed = None; start = None; length = None
for l in lines:
    k, v = l.split(':', 1)
    v = v.strip()
    if k == 'Seed': seed = v
    elif k == 'Password start': start = int(v)
    elif k == 'Password length': length = int(v)
print(f'seed={seed!r} start={start} length={length}')

s = extend(seed, start + length - 1)
pw = s[start-1:start-1+length]
print('P1 password:', pw)
print('len(s):', len(s))