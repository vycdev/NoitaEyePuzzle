"""Independent label-location simulation; chart inverse acts on card locations."""
def inverse(p):
 q=[0]*len(p)
 for i,x in enumerate(p):q[x]=i
 return q
def codec(k,seq,decode):
 n=len(k['deck']);A=len(k['read']);loc=inverse(k['deck']);U=[inverse(u) for u in k['actions']];hist=[A]*k.get('H',0);last=None;out=[];guards=0;spare=min(set(range(n))-set(k['read']))
 for v in seq:
  P=loc.copy()
  if k['id']!='TB3':
   for a in hist:
    if a<A:
     for x,y in k['chart_pairs'][a]:P=[y if p==x else x if p==y else p for p in P]
  if last is not None and P[last] in k['read']:
   other=P.index(spare);P[last],P[other]=P[other],P[last];guards+=1
  a=k['read'].index(P[v]) if decode else v;c=v if decode else P.index(k['read'][a]);assert c!=last
  out.append(a if decode else c);last=c;loc=[U[a][p] for p in loc]
  if k.get('H'):hist=(hist+[a])[-k['H']:]
 return out,guards
def verify(q):
 k=q['key'];R=set(k['read']);F=set(k['regionF']);N=set(k['regionN']);assert F.isdisjoint(N) and F|N==set(range(83))
 assert all(sorted(u)==list(range(83)) for u in k['actions']);assert sorted(k['deck'])==list(range(83))
 for ps in k.get('chart_pairs',[]):
  for x,y in ps:assert x!=y and (x in R or y in R) and ((x in F and y in F) or (x in N and y in N))
 chars=0
 for p,c,tr in zip(q['pt'],q['S'],q['trace']):
  d,g=codec(k,c,True);e,g2=codec(k,p,False);assert d==p and e==c and g==g2==tr['guards'];chars+=len(p)
 return chars
