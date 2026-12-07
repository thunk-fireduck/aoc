import re, sys

buttons_line = open('aoc2026/day5_input.txt').read().strip()
buttons = re.findall(r'\[([^\]]+)\]', buttons_line)
print("buttons:", buttons)

# state: displayed value (string of digits). Start '0'.
# BFS over at most 3 presses; collect every reachable number as int.
from collections import deque

def apply(val, b):
    # b is the raw button spec like '9', '*6', '/3', '0->5', 'oct', 'bksp'
    if b.startswith('*'):
        return str(int(val) * int(b[1:]))
    if b.startswith('/'):
        return str(int(val) // int(b[1:]))
    if b == 'oct':
        return format(int(val), 'o')
    if b == 'bksp':
        return str(int(val[:-1]) if len(val) > 1 else 0)
    if '->' in b:
        a, c = b.split('->')
        return val.replace(a, c)
    # plain append digit(s): '[A]' appends A (A is a single digit per rules;
    # handle multi-char defensively)
    if val == '0':
        return b
    return val + b

reachable = set()
frontier = ['0']
visited_states = {'0'}
reachable.add(0)
for depth in range(3):
    nxt = []
    for val in frontier:
        for b in buttons:
            nv = apply(val, b)
            reachable.add(int(nv))
            if nv not in visited_states:
                visited_states.add(nv)
                nxt.append(nv)
    frontier = nxt

# Part 1: sum of all distinct reachable numbers
print("count:", len(reachable))
print("SUM_P1:", sum(reachable))