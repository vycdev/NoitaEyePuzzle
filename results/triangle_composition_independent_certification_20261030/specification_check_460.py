#!/usr/bin/env python3
"""Check whether the permitted key/theory description fixes a Latin function.

This is a mathematical ambiguity test, not an implementation or a new reader.
"""
import itertools, json
from pathlib import Path
root=Path(__file__).resolve().parent
cells=json.loads((root/'KEYS.json').read_text())
assert len(cells)==24
for cell in cells:
 k=cell['key']; n=k['N']; a=k['A']
 assert k['deck']==list(range(n)) and len(k['read'])==a
 assert len(set(k['read']))==a and all(0<=x<n for x in k['read'])
 assert len(k['actions'])==a and all(sorted(p)==list(range(n)) for p in k['actions'])
assert len({(c['N'],c['A'],c['law'],c['arm']) for c in cells})==24
for a in (2,3):
 # Each function is Latin separately in each of the three history coordinates.
 f=lambda h: sum(h)%a
 g=lambda h: (sum(h)+1)%a
 hs=list(itertools.product(range(a),repeat=3))
 for fn in (f,g):
  for coordinate in range(3):
   for base in hs:
    vals=[]
    for x in range(a):
     h=list(base);h[coordinate]=x;vals.append(fn(h))
    assert sorted(vals)==list(range(a))
 assert f((0,0,0))!=g((0,0,0))
 print(f'A={a}: both Latin in each history coordinate; at (0,0,0) indexes are {f((0,0,0))} and {g((0,0,0))}')
print('24 literal key definitions distinct and positional actions are permutations')
