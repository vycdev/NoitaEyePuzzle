"""Independent inverse-location replay and protected-block null checks."""
import collections,itertools

def inverse(p):
 q=[0]*len(p)
 for i,v in enumerate(p):q[v]=i
 return q

def codec(k,values,decode=False):
 pos=inverse(k['deck']);actions=[inverse(p) for p in k['actions']];reads=k['read'];last=None;out=[]
 for v in values:
  faces=[pos.index(site) for site in reads]
  if last in faces:
   j=faces.index(last);spare=next(i for i in range(len(pos)) if i not in reads);faces[j]=pos.index(spare)
  a=faces.index(v) if decode else v
  c=faces[a];assert c!=last
  out.append(a if decode else c);pos=[actions[a][site] for site in pos];last=c
 return out

def physical(p):
 k=p['key'];n=len(k['deck']);assert sorted(k['deck'])==list(range(n))
 for a in k['actions']:assert sorted(a)==list(range(n))
 for x,y in zip(p['pt'],p['S']):assert codec(k,x)==y and codec(k,y,True)==x
 return sum(map(len,p['pt']))

def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def null_verify(p,q):
 P=q['receipt']['P'];assert sorted(P)==list(range(83))
 for i,(a,b) in enumerate(zip(p['S'],q['S'])):
  opening=max(lcp(a,x) for j,x in enumerate(p['S']) if j!=i)
  assert a[:opening+1]==b[:opening+1] and collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
 for h in p['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert q['S'][i][start:start+h['length']]==[P[x] for x in p['S'][i][start:start+h['length']]]
 assert [lcp(a,b) for a,b in itertools.combinations(p['S'],2)]==[lcp(a,b) for a,b in itertools.combinations(q['S'],2)]
