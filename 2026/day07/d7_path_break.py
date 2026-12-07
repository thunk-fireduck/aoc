"""Print every line defining/using each node on the X->anchor path, to find where propagation breaks."""
import re, collections
lines = [l for l in open('day7_input.txt').read().splitlines() if l.strip()]
re_at  = re.compile(r'^([A-Z]+) is at (-?\d+),(-?\d+)$')
re_off = re.compile(r'^([A-Z]+) is ([+-]?-?\d+),([+-]?-?\d+) from ([A-Z]+)$')
re_mid = re.compile(r'^([A-Z]+) is between ([A-Z]+) and ([A-Z]+)$')
anchors = collections.defaultdict(set)
for ln in lines:
    m=re_at.match(ln)
    if m: anchors[m.group(1)].add((int(m.group(2)),int(m.group(3))))
anchor_names={n for n,v in anchors.items() if len(v)==1}

path=['X','DFKC','RBRW','GN','CGCSW','RBRC','WTWBVM','WCRQCK','DGMN']
for node in path:
    subj=[]; refd=[]
    for i,ln in enumerate(lines,1):
        toks=re.findall(r'[A-Z]+',ln)
        if toks and toks[0]==node: subj.append((i,ln))
        elif node in toks: refd.append((i,ln))
    print(f'=== {node}  (subject lines: {len(subj)}, appears-as-ref: {len(refd)}) ===')
    for i,ln in subj:
        tag='ANCHORED' if node in anchor_names else 'unanchored-subj'
        print(f'   L{i} [{tag}] {ln}')
    # only show a couple ref lines
    for i,ln in refd[:3]:
        print(f'   L{i} [ref] {ln}')