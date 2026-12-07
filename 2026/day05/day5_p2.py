import re
from collections import deque

def apply(val, b):
    # returns new integer displayed value, or None if press does nothing
    # leading-zero strings never arise: append only fires when val=='0'
    # (replacing 0), oct/bksp/div keep canonical ints.
    if b.startswith('*'):
        nv = val * int(b[1:])
    elif b.startswith('/'):
        nv = val // int(b[1:])
    elif b == 'oct':
        nv = int(format(val, 'o'))
    elif b == 'bksp':
        nv = val // 10
    elif '->' in b:
        a, c = b.split('->')
        # string replace on the display; for canonical int display,
        # val==0 displays '0', replace works on str form
        s = str(val).replace(a, c)
        nv = int(s) if s else 0
    else:
        # append digit button
        if val == 0:
            nv = int(b)
        else:
            nv = int(str(val) + b)
    # safety feature: if it would exceed 4 digits, press does nothing
    if nv > 9999:
        return None
    return nv

def closure_sum(buttons):
    seen = {0}
    dq = deque([0])
    while dq:
        v = dq.popleft()
        for b in buttons:
            nv = apply(v, b)
            if nv is not None and nv not in seen:
                seen.add(nv)
                dq.append(nv)
    return sum(seen), len(seen)

# --- validate against official example (expected 35332647) ---
ex = closure_sum(['9', '*9', '/2', '1->9', 'oct', 'bksp'])
print("example:", ex, "->", "PASS" if ex[0] == 35332647 else "FAIL")

# --- real input ---
line = open('aoc2026/day5_input.txt').read().strip()
buttons = re.findall(r'\[([^\]]+)\]', line)
print("buttons:", buttons)
total, count = closure_sum(buttons)
print("distinct:", count)
print("SUM_P2:", total)