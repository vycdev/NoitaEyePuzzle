#!/usr/bin/env python3
"""Post-seal length-by-length brute-force validation, no new scientific table."""
import collections,itertools
import study as s
fixtures=[(3,2,'K0',set(),False),(4,3,'LF3',{1,2,5,6},True),(5,2,'LF4',{2,6},True)]
for n,pair,kind,diffs,guard in fixtures:
 for length in range(1,9):
  observations=collections.Counter(); us=s.actions(n,pair)
  for word in itertools.product((0,1),repeat=length):
   st=s.initial(n); bits=[]
   for t,a in enumerate(word,1):
    st,eq=s.pull_step(st,a,a^(t in diffs),kind,guard,us); bits.append(int(eq))
   observations[(tuple(bits),st[0]!=st[1],st[0]==st[1] and st[2]==st[3] and st[4]==st[5])]+=1
  for representation in (s.pull_step,s.loc_step):
   states={(s.initial(n),()):1}
   for t in range(1,length+1):
    nxt=collections.defaultdict(int)
    for (st,mask),weight in states.items():
     for a in (0,1):
      ns,eq=representation(st,a,a^(t in diffs),kind,guard,us)
      nxt[(ns,mask+(int(eq),))]+=weight
    states=nxt
   actual=collections.Counter()
   for (st,mask),weight in states.items():
    actual[(mask,st[0]!=st[1],st[0]==st[1] and st[2]==st[3] and st[4]==st[5])]+=weight
   assert actual==observations
print('PASS: 24 fixture-length combinations, all paired words and terminal equality filters')
