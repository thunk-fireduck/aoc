import re, collections

lines = [l for l in open('day7_input.txt').read().splitlines() if l.strip()]
re_at  = re.compile(r'^([A-Z]+) is (?:at )?-?\d+,-?\d+$')
re_off = re.compile(r'^([A-Z]+) is [+-]?-?\d+,[+-]?-?\d+ from ([A-Z]+)$')
re_mid = re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')

subject = set()          # names defined as subject of some line
direct_pos = {}          # name -> coord (from 'at')
off_base = collections.Counter()   # base name -> how many offset lines reference it
off_of = collections.defaultdict(list)  # name -> list of (dx,dy,base)
mid_of  = collections.defaultdict(list)  # name -> list of (a,b)

for ln in lines:
    m = re_at.match(ln)
    if m:
        subject.add(m.group(1))
        direct_pos.setdefault(m.group(1), []).append(ln)
        continue
    m = re_off.match(ln)
    if m:
        name, base = m.group(1), m.group(2)
        subject.add(name)
        off_base[base] += 1
        # parse dx,dy
        mm = re.match(r'^([A-Z]+) is ([+-]?-?\d+),([+-]?-?\d+) from ([A-Z]+)$', ln)
        off_of[name].append((int(mm.group(2)), int(mm.group(3)), mm.group(4)))
        continue
    m = re_mid.match(ln)
    if m:
        name, a, b = m.group(1), m.group(2), m.group(3)
        subject.add(name)
        mid_of[name].append((a, b))
        continue

print('total subject names:', len(subject))
print('names with an "at" def:', len(direct_pos))
dangling = sorted(b for b in off_base if b not in subject)
print('DANGLING offset bases (referenced as base, never a subject):', len(dangling))
print(dangling)
# how many times is each dangling base referenced?
for b in dangling:
    print('   dangling base', b, 'referenced', off_base[b], 'time(s)')

# Which names are ONLY reachable via a dangling base? i.e. their offset base is dangling AND they have no other def
only_via_dangling = []
for name in off_of:
    bases = {b for _,_,b in off_of[name]}
    if all(b in set(dangling) for b in bases):
        only_via_dangling.append(name)
print('names whose every offset base is dangling:', len(only_via_dangling))
print('   includes X?', 'X' in only_via_dangling, ' includes RBRW?', 'RBRW' in only_via_dangling)

# Is DFKC special? count its references
print('DFKC in dangling?', 'DFKC' in set(dangling))
# who references DFKC
print('names offset from DFKC:', [n for n in off_of for dx,dy,b in off_of[n] if b=='DFKC'])