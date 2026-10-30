"""Physical replay copied unchanged from step 615; uses inverse positions."""
import itertools,hashlib
def prefix(a,b):
 i=0
 while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
 return i
def inv(x):
 a=[0]*len(x)
 for i,v in enumerate(x):a[v]=i
 return a
def physical(c):
 k=c['key'];n=len(k['deck']);A=len(k['read']);assert sorted(k['deck'])==list(range(n));spare=min(set(range(n))-set(k['read']));assert len(set(k['read']))==A
 inverses=[inv(x) for x in k['actions']]
 for a,t in enumerate(k['tapes']):
  p=list(range(n))
  for i,j in t:p[i],p[j]=p[j],p[i]
  assert k['actions'][a]==[k['S'][j] for j in p]
 traces=[]
 for pt,ct,expected in zip(c['pt'],c['S'],c['guards']):
  outs=[]
  for decode,seq in ((False,pt),(True,ct)):
   pos=inv(k['deck']);hist=[];last=None;out=[];guards=0;trace=[]
   for v in seq:
    sites=k['read'] if c['family']=='K0' else [k['read'][(sum(hist)-a)%A] for a in range(A)]
    eff=pos[:]
    if last is not None and eff[last] in sites:
     idx=eff.index(spare);eff[idx],eff[last]=eff[last],eff[idx];guards+=1
    a=sites.index(eff[v]) if decode else v; face=v if decode else eff.index(sites[a]);assert face!=last
    out.append(a if decode else face);last=face;pos=[inverses[a][p] for p in pos];hist=(hist+[a])[-3:] if c['family']!='K0' else []
    trace.append([a,face,guards,hashlib.sha256(bytes(pos)).hexdigest()])
   assert out==(pt if decode else ct) and guards==expected;outs.append(trace)
  assert outs[0]==outs[1];traces.append(outs[0])
 assert [prefix(a,b) for a,b in itertools.combinations(c['pt'],2)]==[prefix(a,b) for a,b in itertools.combinations(c['S'],2)]==[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
 return traces
