"""Independent literal physical encoders/decoders and null preservation checks."""
from collections import Counter

def k0(k,seq,decode=False):
 deck=k['deck'][:];read=k['read'];A=len(read);last=None;out=[]
 for v in seq:
  sites=[k['spare'] if last is not None and deck[x]==last else x for x in read]
  if decode:
   a=next(i for i,x in enumerate(sites) if deck[x]==v);out.append(a);c=v
  else:
   a=v;c=deck[sites[a]];out.append(c)
  deck=[deck[x] for x in k['actions'][a]];last=c
 return out

def content(k,seq,decode=False):
 deck=k['deck'];q=k['q0'];h=k['h0'];z=k['z0'];n=k['n'];out=[]
 for v in seq:
  if decode:
   a=(deck.index(v)-q-h)%n;assert a<k['A'];out.append(a)
  else:
   a=v;out.append(deck[(q+h+a)%n])
  z=(z+a)%k['m'];fire=a>=h if k['direction']=='UP' else a<=h
  q=(q+k['c']+(z if fire else 0))%n;h=a
  if fire:z=0
 return out

def original(p):
 codec=content if p['key']['kind']=='CONTENT_BATCH' else k0
 assert len(p['pt'])==len(p['S'])==9
 for plain,cipher in zip(p['pt'],p['S']):
  assert codec(p['key'],plain)==cipher and codec(p['key'],cipher,True)==plain
  assert all(x!=y for x,y in zip(cipher,cipher[1:]))
 return sum(map(len,p['pt']))

def null(parent,p):
 S=parent['S'];T=p['S'];P=p['null_receipt']['P'];assert sorted(P)==list(range(83))
 assert all(len(x)==len(y) and Counter(x)==Counter(y) and all(a!=b for a,b in zip(y,y[1:])) for x,y in zip(S,T))
 def prefix(a,b):
  return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
 for i,s in enumerate(S):
  opening=max(prefix(s,x) for j,x in enumerate(S) if j!=i)
  assert T[i][:opening+1]==s[:opening+1]
 for h in parent['H']:
  for body,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   for t in range(start,start+h['length']):assert T[body][t]==P[S[body][t]]
 return sum(map(len,T))
