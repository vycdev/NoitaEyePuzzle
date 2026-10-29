import json, itertools, pathlib, time
from core import *
R=pathlib.Path(__file__).parent
checks=[]
for i in range(32):
 d=1+i%5; start=d+1+i%8;length=13+i%9;n=start+length+3
 a=[0]*n;b=[0]*d+[1]*(n-d)
 b[start:start+length]=[0]*length
 for limit in (64,0):
  x=events(a,b,limit);y=independent(a,b,limit);assert x==y and x[1]==[(start,start+length)]
 c=b[:];c[start+length//2]=1
 assert all(e-s<length for s,e in events(a,c,0)[1]);checks.append([d,start,length])
a=[0]*49;b=[0]*24+[1]*4+[0]*4+[1]*4+[0]*13
assert events(a,b)[2] and independent(a,b)[2]
for t in range(24,49):
 c=b[:];c[t]=1-c[t];assert not events(a,c)[2] and not independent(a,c)[2]
assert events([0]*5,[0]*5)==(5,[],False)
assert events([0,0],[1,0])==(0,[],False)
a=[0]*100;b=[0]*5+[1]*62+[0]*20+[1]*13
assert events(a,b,64)[1]==[(67,70)] and events(a,b,0)[1]==[(67,87)]
for A in (27,30):
 tb,q=keys(247900000+A,A)
 for k in (tb,q,shuffle(tb,1),shuffle(q,1)):
  assert legal(k)
  w=[i%A for i in range(500)];s=encode(k,w);assert decode(k,s)==w and all(a!=b for a,b in zip(s,s[1:]))
  if k['id']=='Q4':
   D=k['deck'][:]; emitted=[]
   for a in w:
    emitted.append(D[k['read'][a]]);D=[D[x] for x in k['actions'][a]]
    if len(emitted)>=4:assert [D[x] for x in k['quarantine']]==emitted[-4:]
(R/'FIXTURES.json').write_text(json.dumps(dict(status='PASS',distinct_injections=checks,mask_bit_flips=25,full_mask_no_trailing_inequality=True,zero_and_prefix=True,clipping=True,roundtrip_mechanisms=8),indent=2)+'\n')
print('fixtures passed')
