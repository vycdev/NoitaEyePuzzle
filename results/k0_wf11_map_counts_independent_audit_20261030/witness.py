#!/usr/bin/env python3
from audit import rows,physical,P
from collections import deque
import json

def shortest(k,l,n,A):
 r,p=k;s,q=l;d=tuple(range(n));todo=deque([(d,d,())]);seen={(d,d)}
 while todo:
  x,y,w=todo.popleft()
  for a in range(A):
   z=w+(a,)
   if x[r[a]]!=y[s[a]]:return {'word':z,'last_outputs':[x[r[a]],y[s[a]]]}
   xx=tuple(x[p[a][i]] for i in range(n));yy=tuple(y[q[a][i]] for i in range(n))
   if (xx,yy) not in seen:seen.add((xx,yy));todo.append((xx,yy,z))
 return None

def legal(k,n):
 r,p=k
 def par(t):return sum(t[i]>t[j] for i in range(n) for j in range(i+1,n))%2
 return len(set(r))==len(r) and all(sorted(t)==list(range(n)) for t in p) and len({par(t) for t in p})==1 and all(p[a][r[b]]!=r[a] for a in range(len(r)) for b in range(len(r)))
seen={};dup=None;first=None;distinct=None
for key,c,_ in rows(P/'generated/tree_a/generated/N5A2.bin',5,2):
 if first is None:first=(key,c)
 if distinct is None and key[0]==first[0][0] and c!=first[1]:distinct=(key,c)
 if c in seen:dup=(seen[c],key,c);break
 seen[c]=key
assert dup and distinct and legal(first[0],5)
assert shortest(dup[0],dup[1],5,2) is None
w=shortest(first[0],distinct[0],5,2);assert w
# Explicit named inputs: input exchange is not quotiented. Explicit output names differ.
renamed=(first[0][0][::-1],first[0][1][::-1]);assert shortest(first[0],renamed,5,2)['word']==(0,)
# Test rejection of bad parity and a no-double violation independently.
r,p=first[0];t=list(p[0]);t[0],t[1]=t[1],t[0]
assert not legal((r,(tuple(t),p[1])),5)
bad=list(p[0]);i=bad.index(r[0]);j=r[0];bad[i],bad[j]=bad[j],bad[i]
assert not legal((r,(tuple(bad),p[1])),5)
obj={'duplicate':{'first':dup[0],'second':dup[1],'class':dup[2],'physical_word_search':'no distinguishing word'},'distinct_same_readers':{'first':first[0],'second':distinct[0],'distinguishing_word':w},'named_input_swap_distinguished_at':[0], 'rejection_checks':'unequal parity and prohibited reader image rejected'}
(P/'WITNESSES.json').write_text(json.dumps(obj,indent=2)+'\n');print(json.dumps(obj))
# Direct physical-coordinate conjugacy, keeping the same named output faces.
import itertools
h=(2,4,0,3,1);hi=tuple(h.index(i) for i in range(5));r,p=first[0]
rr=tuple(h[x] for x in r);pp=tuple(tuple(h[t[hi[i]]] for i in range(5)) for t in p)
def emit(deck,read,actions,word):
 out=[]
 for a in word:
  out.append(deck[read[a]])
  deck=tuple(deck[actions[a][i]] for i in range(5))
 return tuple(out)
for length in range(7):
 for word in itertools.product(range(2),repeat=length):
  assert emit(tuple(range(5)),r,p,word)==emit(hi,rr,pp,word)
# Re-label the output face read by input 0; the one-letter word changes.
outswap=list(range(5));outswap[r[0]],outswap[(r[0]+1)%5]=outswap[(r[0]+1)%5],outswap[r[0]]
assert emit(tuple(range(5)),r,p,(0,))!=emit(tuple(outswap),r,p,(0,))
obj['coordinate_conjugacy']='all binary words of lengths 0..6, physical decks and consistently relabelled readers/actions'
obj['output_names']='a face-label swap changes a one-input output'
(P/'WITNESSES.json').write_text(json.dumps(obj,indent=2)+'\n')
