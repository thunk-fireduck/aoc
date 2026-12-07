import re, collections, fractions

lines = open('day7_input.txt').read().splitlines()
defs = []  # (lineno, name, kind, payload)
direct = {}
offsets = collections.defaultdict(list)  # name -> [(dx,dy), ...]
mids = collections.defaultdict(list)    # name -> [(a,b), ...]

re_at = re.compile(r'^([A-Z]+) is (?:at )?(-?\d+),(-?\d+)$')
re_off = re.compile(r'^([A-Z]+) is ([+-]-?\d+|[+-]\d+),([+-]-?\d+|[+-]\d+) from ([A-Z]+)$')
re_mid = re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')

bad = []
for i, ln in enumerate(lines, 1):
    if not ln.strip():
        continue
    m = re_at.match(ln)
    if m:
        name, x, y = m.group(1), int(m.group(2)), int(m.group(3))
        defs.append((i, name, 'at', (x, y)))
        direct.setdefault(name, []).append((x, y))
        continue
    m = re_off.match(ln)
    if m:
        name = m.group(1); dx = int(m.group(2)); dy = int(m.group(3)); base = m.group(4)
        offsets[name].append((dx, dy))
        continue
    m = re_mid.match(ln)
    if m:
        name, a, b = m.group(1), m.group(2), m.group(3)
        mids[name].append((a, b))
        continue
    bad.append((i, ln))

print('parsed lines:', len(defs) + sum(len(v) for v in offsets.values()) + sum(len(v) for v in mids.values()), 'of', len(lines))
print('bad/unparsed:', len(bad))
for i, ln in bad[:10]:
    print('  BAD', i, repr(ln))

# duplicate/conflicting definitions?
conf_at = {n: v for n, v in direct.items() if len(set(v)) > 1}
print('names with multiple direct coords:', len(conf_at))
for n, v in list(conf_at.items())[:10]:
    print('  ', n, v)
dup_off = {n: v for n, v in offsets.items() if len(v) > 1}
dup_mid = {n: v for n, v in mids.items() if len(v) > 1}
print('names with multiple offset defs:', len(dup_off))
print('names with multiple between defs:', len(dup_mid))
for n, v in list(dup_off.items())[:10]:
    print('  off', n, v)
for n, v in list(dup_mid.items())[:10]:
    print('  mid', n, v)

# resolve everything: name -> (x, y) or unresolved
pos = {}
for n, v in direct.items():
    pos[n] = v[0]  # if conflicts exist, take first (flagged above)

def resolve_mid(name):
    # between A and B: midpoint; both must be known
    pairs = mids[name]
    a, b = pairs[0]
    if a in pos and b in pos:
        xa, ya = pos[a]; xb, yb = pos[b]
        pos[name] = (fractions.Fraction(xa + xb, 2), fractions.Fraction(ya + yb, 2))
        return True
    return False

def resolve_off(name):
    outs = []
    for dx, dy in offsets[name]:
        base = None
        # need base name; re-extract from line
        outs.append((dx, dy))
    return outs

# general fixpoint: iterate
off_lines = collections.defaultdict(list)  # name -> list of (dx,dy,base)
mid_lines = collections.defaultdict(list)
re_off2 = re.compile(r'^([A-Z]+) is ([+-]?-?\d+),([+-]?-?\d+) from ([A-Z]+)$')
for i, ln in enumerate(lines, 1):
    m = re_off2.match(ln)
    if m:
        off_lines[m.group(1)].append((int(m.group(2)), int(m.group(3)), m.group(4)))
    m = re_mid.match(ln)
    if m:
        mid_lines[m.group(1)].append((m.group(2), m.group(3)))

changed = True
iters = 0
while changed and iters < 50:
    changed = False
    iters += 1
    for n, lst in off_lines.items():
        if n in pos:
            continue
        for dx, dy, base in lst:
            if base in pos:
                bx, by = pos[base]
                pos[n] = (fractions.Fraction(bx) + dx, fractions.Fraction(by) + dy)
                changed = True
                break
    for n, lst in mid_lines.items():
        if n in pos:
            continue
        for a, b in lst:
            if a in pos and b in pos:
                xa, ya = pos[a]; xb, yb = pos[b]
                pos[n] = (fractions.Fraction(xa + xb, 2), fractions.Fraction(ya + yb, 2))
                changed = True
                break

print('iters:', iters, 'resolved:', len(pos), 'of', len(set([d[1] for d in defs]) | set(off_lines) | set(mid_lines)))
unres = set(list(off_lines) + list(mid_lines) + list(direct)) - set(pos)
print('unresolved names:', len(unres), sorted(unres)[:20])

# THE QUESTION: X
if 'X' in pos:
    x, y = pos['X']
    print('X =', x, ',', y, ' integral:', x.denominator == 1 and y.denominator == 1 if hasattr(x, 'denominator') else True)
    print('XANS=%d,%d' % (x, y) if x.denominator == 1 and y.denominator == 1 else 'XANS=FRACTION')
else:
    print('X UNRESOLVED')
    # why? show all lines mentioning X or DFKC
    for i, ln in enumerate(lines, 1):
        if re.search(r'\bX\b|DFKC', ln):
            print(i, ln)