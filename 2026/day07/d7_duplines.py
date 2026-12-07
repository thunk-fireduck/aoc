"""Test X=RBRW identity AND check the duplicate-line structure + GRM's nature."""
import re, collections
lines=[l for l in open('day7_input.txt').read().splitlines() if l.strip()]
print('total nonempty:', len(lines))
print('L127:', repr(lines[126]))
print('L777:', repr(lines[776]))
print('identical?', lines[126]==lines[776])

# duplicate subject lines: do any subject NAMES repeat with identical definition?
re_at=re.compile(r'^([A-Z]+) is at (-?\d+),(-?\d+)$')
re_off=re.compile(r'^([A-Z]+) is ([+-]?-?\d+),([+-]?-?\d+) from ([A-Z]+)$')
re_mid=re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')
subj=collections.defaultdict(list)
for i,ln in enumerate(lines,1):
    s=re.match(r'^([A-Z]+)',ln).group(1)
    subj[s].append((i,ln))
# subjects with >1 definition line
multi={s:v for s,v in subj.items() if len(v)>1}
print('subjects with >1 def line:', len(multi))
# show a few
for s,v in list(multi.items())[:5]:
    print('  ',s,[i for i,_ in v], [ln for _,ln in v])

# Is GRM a subject anywhere? what lines use it?
print('--- GRM as subject:', subj.get('GRM','NONE'))
grm_ref=[(i,ln) for i,ln in enumerate(lines,1) if re.search(r'\bGRM\b',ln)]
print('--- GRM referenced in', len(grm_ref),'lines; first 4:')
for i,ln in grm_ref[:4]: print('   L%d'%i, ln)