from cg1027_common import *
clock('stage1_controls_start')
def brute(ct,cr,n,a,dom):
 found=set()
 for w in itertools.product(*dom):
  moves=physical_actions(n,a,w)
  for q in itertools.permutations(range(n)):
   text=[];ok=True
   for body,known in zip(ct,cr):
    pos=list(q);out=[]
    for t,label in enumerate(body):
     site=pos[label]
     if site%3 or site//3>=a:ok=False;break
     letter=site//3
     if t<len(known)and known[t]!=letter:ok=False;break
     out.append(letter);pos=[moves[letter][p]for p in pos]
    if not ok:break
    text.append(out)
   if ok:found.add((tuple(w),q,tuple(map(tuple,text))))
 return found
rows=[];uniform=[];exposed=[];faults=[]
try:
 # Full node-state streams with exact no-language order on historical calls.
 for i in range(2):
  p=historical(H981/f'inputs/whole{i}.in');p['cap']=30
  a,sa=solve(f'uniform{i}_original',p,engine='original')
  b,sb=solve(f'uniform{i}_reference',p,engine='reference',trace=True)
  c,sc=solve(f'uniform{i}_port',p,arm=0,model=False,trace=True)
  assert keyset(a)==keyset(b)==keyset(c)
  for key in ['nodes','branches','words','prefix_rejected','hits']:assert sa[key]==sb[key]==sc[key],key
  assert sb['stream_hash']==sc['stream_hash']
  uniform.append(dict(case=i,original=sa,reference=sb,port=sc,exact_node_stream=True))
 for i in range(12):
  rng=random.Random(1027100000+i);n=6;a=2;w=[rng.randrange(a)for _ in range(4)];q=list(range(n));rng.shuffle(q);text=[[rng.randrange(a)for _ in range(7+b)]for b in range(3)];ct=encrypt(text,w,q,n,a);cr=[b[:i%4]for b in text]
  if i%3==2:ct[2][-1]=(ct[2][-1]+1)%n
  p=dict(n=n,a=a,base=a,cap=30,limit=500000,mode=1,dom=[list(range(a))for _ in range(4)],q=[-1]*n,ct=ct,cr=cr)
  expected=brute(ct,cr,n,a,p['dom']);got,s=solve(f'tiny{i}',p,model=False)
  assert s['exhaustive']and keyset(got)==expected,('tiny',i,len(expected),len(got))
  for h in got:assert decode(ct,h['w'],h['q'],n,a)==h['text']
  rows.append(dict(case=i,nominal_complete_keys=16*720,keys=len(expected),set_sha256=hashlib.sha256(repr(sorted(expected)).encode()).hexdigest(),call=s))
 for i in range(4):
  p=historical(H981/f'inputs/whole{i}.in');p['cap']=30
  hs,s=solve(f'exposed{i}',p);ans=read(H981/f'answers/whole{i}.json');assert s['exhaustive']and len(hs)==1
  assert hs[0]['q']==ans['q']and hs[0]['w']==ans['w']and decode(p['ct'],hs[0]['w'],hs[0]['q'])==ans['source']['plaintext']
  exposed.append(dict(plant=i,correct=1027,call=s))
 for fault,label in [(3,'wrong_action_table'),(4,'dropped_forced_card'),(5,'language_score_acceptance')]:
  p=historical(H981/'inputs/whole0.in');ans=read(H981/'answers/whole0.json');p.update(cap=5,dom=[[v]for v in ans['w']],fault=fault)
  if fault!=4:p['q']=ans['q']
  hs,s=solve('fault'+str(fault),p)
  caught=not any(h['w']==ans['w']and h['q']==ans['q']for h in hs)
  assert caught,(label,'NOT_CAUGHT')
  faults.append(dict(fault=label,caught=True,call=s,oracle='Exposed physical truth must be present; its omission is detected'))
 write(R/'CONTROLS1027.json',dict(status='PASS',reduced=rows,uniform=uniform,exposed=exposed,faults=faults,control_rule='Any assertion stops further scientific work; no post-exposure repairs'))
 clock('stage1_complete',reduced=12,exposed=4,faults=3)
except Exception as e:
 write(R/'CONTROLS1027.json',dict(status='FAIL_STOP',error=repr(e),reduced=rows,uniform=uniform,exposed=exposed,faults=faults));raise
