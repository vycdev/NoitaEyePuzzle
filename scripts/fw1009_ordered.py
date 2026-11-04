"""Exact ordered nine-fork subsequence count by a backwards-updated streaming DP.

Counts positions, including repeated windows, with the same1002 opening tree.
Each state retains only the prefixes/unequal letters needed by future bodies.
No plaintext or actual puzzle ciphertext enters this counter.
"""
from fw1009_common import *
from fw1009_tree import supported

def ordered(rows,prune=True):
 if prune:
  n,s=supported(rows)
  if not n:return 0
  ids=set().union(*s.values());rows=[r for r in rows if r['line']in ids]
 left0=collections.defaultdict(collections.Counter);leftpairs=collections.Counter();leftcontains=collections.defaultdict(collections.Counter)
 left=collections.defaultdict(collections.Counter);three=collections.defaultdict(collections.Counter)
 four=collections.defaultdict(collections.Counter);five=collections.defaultdict(collections.Counter)
 six=collections.defaultdict(collections.Counter);pairs=collections.Counter();contains=collections.defaultdict(collections.Counter);answer=0
 for row in sorted(rows,key=lambda r:r['line']):
  t=row['text'];n=len(t)
  # Reverse update order enforces strict source-position increase.
  if n>=25:
   p,c=t[:20],t[20]
   answer+=pairs[p]-contains[p][c]
   cs=six[p];added=sum(cs.values())-cs[c];pairs[p]+=added;contains[p][c]+=added
   for x,v in list(cs.items()):
    if x!=c:contains[p][x]+=v
   prev=five[t[:9]];six[p][c]+=sum(prev.values())-prev[t[9]]
  if n>=6:
   p,c=t[:5],t[5]
   for(p9,c9,c3),v in list(four[p].items()):
    if p9[5]!=c and c3!=c:five[p9][c9]+=v
  if n>=11:
   p,c=t[:5],t[5]
   for c3,v in list(three[p].items()):
    if c3!=c:four[p][t[:9],t[9],c3]+=v
  if n>=6:
   prev=left[t[:2]];three[t[:5]][t[5]]+=sum(prev.values())-prev[t[2]]
  if n>=30:
   p,c=t[:24],t[24]
   left[t[:2]][t[2]]+=leftpairs[p]-leftcontains[p][c]
   cs=left0[p];added=sum(cs.values())-cs[c];leftpairs[p]+=added;leftcontains[p][c]+=added
   for x,v in list(cs.items()):
    if x!=c:leftcontains[p][x]+=v
   left0[p][c]+=1
 return answer

def census(rows):
 from fw1009_tree import all_count
 total=all_count(rows);same=A=0
 by=collections.defaultdict(list)
 for r in rows:by[r['runo']].append(r)
 for rr in by.values():
  n=all_count(rr);same+=n
  if n:A+=ordered(rr)
 assert 0<=A<=same<=total
 return dict(A=A,B=same-A,C=total-same,total=total,bits={k:(math.log2(v)if v else None)for k,v in [('A',A),('B',same-A),('C',total-same),('total',total)]})

def oracle():
 from fw1009_tree import tuples,census as original
 tests=[]
 # Source-bounded tiny induced sets, plus exact synthetic nine-fork trees.
 def text(b):
  s=['a']*35;s[2]='b'if b>=3 else'c'
  if b<3:s[24]='def'[b]
  else:
   s[5]='d'if b==3 else'e'if b==5 else'f'
   if b in[4,6,7,8]:s[9]='g'if b==4 else'h'
   if b>=6:s[20]='ijk'[b-6]
  return''.join(s)
 for forward in [True,False]:
  rs=[dict(text=text(b),runo=1,line=i+1)for i,b in enumerate([b for b in range(9)for _ in range(2)])]
  if not forward:
   rs.reverse()
   for i,r in enumerate(rs):r['line']=i+1
  want=sum(1 for _ in tuples(rs,increasing=True));got=ordered(rs);assert got==want and got==(512 if forward else 0);tests.append(dict(ordered_witness=forward,rows=len(rs),A=got))
 for seed in range(1009000100,1009000140):
  rng=random.Random(seed);rs=[]
  for b in range(9):
   for _ in range(rng.randrange(1,3)):rs.append(dict(text=text(b),runo=1,line=0))
  rng.shuffle(rs)
  for j,r in enumerate(rs):r['line']=j+1
  want=sum(1 for _ in tuples(rs,increasing=True));got=ordered(rs);assert got==want,(seed,got,want);assert census(rs)==original(rs);tests.append(dict(seed=seed,rows=len(rs),A=got))
 write(R/'ORDERED_ORACLE1009.json',dict(passed=True,tests=tests,algorithm='StreamingDP with weighted distinctlettertriple states; backwardsupdates; independently checkedagainstoriginalpositionalenumeration'))
if __name__=='__main__':oracle()
