"""Independent direct-deck and inverse-card physical engines; null invariants."""
from collections import Counter
from itertools import combinations
def codec(k,seq,decode=False,reset=None,wrong=False):
 deck=k['deck'][:] if reset is None else reset[:];last=None;out=[];read=k['read'];spare=next(p for p in range(len(deck)) if p not in read)
 for v in seq:
  bank=[deck[p] for p in read]
  if last in bank:bank[bank.index(last)]=deck[spare]
  a=bank.index(v) if decode else v;c=bank[a];assert c!=last;out.append(a if decode else c)
  U=k['actions'][a]
  if wrong:
   nxt=[0]*len(deck)
   for i in range(len(deck)):nxt[U[i]]=deck[i]
   deck=nxt
  else:deck=[deck[U[i]] for i in range(len(deck))]
  last=c
 return out,deck
def inverse_codec(k,seq,decode=False):
 pos=[k['deck'].index(c) for c in range(len(k['deck']))];rev=[[p.index(i) for i in range(len(p))] for p in k['actions']];last=-1;out=[];unused=next(i for i in range(len(pos)) if i not in k['read'])
 for v in seq:
  faces=[pos.index(p) for p in k['read']]
  if last in faces:faces[faces.index(last)]=pos.index(unused)
  letter=faces.index(v) if decode else v;last=faces[letter];out.append(letter if decode else last);pos=[rev[letter][p] for p in pos]
 return out
def physical(q,second=False):
 k=q['key'];N=len(k['deck']);assert sorted(k['deck'])==list(range(N));assert len(set(k['read']))==len(k['read'])
 for a,U in enumerate(k['actions']):
  assert sorted(U)==list(range(N));assert all(U[p]!=k['read'][a] for p in k['read'])
 for pt,ct in zip(q['pt'],q['S']):
  assert codec(k,pt)[0]==ct and codec(k,ct,True)[0]==pt
  if second:assert inverse_codec(k,pt)==ct and inverse_codec(k,ct,True)==pt
 return sum(map(len,q['pt']))
def lcp(a,b):
 n=0
 for x,y in zip(a,b):
  if x!=y:break
  n+=1
 return n
def null_check(p,q):
 P=q['receipt']['P'];assert sorted(P)==list(range(83));assert len(q['S'])==9
 for i,(a,b) in enumerate(zip(p['S'],q['S'])):
  cut=max(lcp(a,c) for j,c in enumerate(p['S']) if i!=j)
  assert len(a)==len(b) and a[:cut+1]==b[:cut+1] and Counter(a)==Counter(b);assert all(x!=y for x,y in zip(b,b[1:]))
 for h in p['H']:
  for body,offset in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert q['S'][body][offset:offset+h['length']]==[P[x] for x in p['S'][body][offset:offset+h['length']]]
 assert [lcp(a,b) for a,b in combinations(p['S'],2)]==[lcp(a,b) for a,b in combinations(q['S'],2)]
 assert q['receipt']['proposals']==2048 and all(1<=x<=100000 for x in q['receipt']['attempts'])
