import sys;sys.dont_write_bytecode=True
from cl1030_census import *
clock('stage1_soundness_start')
rows=[];truths=[];faults=[]
try:
 for i in range(12):
  rng=random.Random(1030100000+i);n=6;a=2;w=[rng.randrange(a)for _ in range(4)];q=list(range(n));rng.shuffle(q);text=[[rng.randrange(a)for _ in range(7+b)]for b in range(3)];ct=encrypt(text,w,q,n,a);cr=[b[:]for b in text]
  if i%3==2:ct[2][-1]=(ct[2][-1]+1)%n
  p=dict(n=n,a=a,base=a,cap=60,limit=1000000,mode=1,fault=0,skip=-1,dom=[list(range(a))for _ in range(4)],q=[-1]*n,ct=ct,cr=cr)
  expected,keys=brute(p);s=call('soundness_tiny'+str(i),p);got=set(s['summary']['survivor_ids']);assert got==expected,('FALSE_DEATH_OR_EXTRA_ROOT',i,sorted(expected),sorted(got))
  row=dict(case=i,physical_keys=keys,nominal_keys=11520,live=sorted(expected),dead=sorted(set(range(16))-expected),call=s);rows.append(row)
  for fault,label in [(3,'wrong_action_table'),(4,'dropped_forced_card'),(6,'overstrong_prune')]:
   x=call(f'fault{fault}_tiny{i}',p,fault);changed=set(x['summary']['survivor_ids'])!=expected
   faults.append(dict(case=i,fault=label,changed_answer=changed,caught=changed,call=x))
 assert all(any(x['changed_answer']for x in faults if x['fault']==label)for label in ['wrong_action_table','dropped_forced_card','overstrong_prune'])
 for i in range(10):
  if i<4:
   p=historical(H981/f'inputs/ladder2_{i}_plant.in');ans=read(H981/f'answers/ladder2_{i}.json');w=ans['w'];kind='exposed992'
  elif i<6:
   p=read(OG/f'power{i-4}_positive_packet.json');w=read(OG/f'answers/power{i-4}.json')['w'];kind='fresh1027_exposed'
  else:
   rng=random.Random(1030110000+i);w=[rng.randrange(27)for _ in range(4)];q=list(range(83));rng.shuffle(q);text=[[rng.randrange(27)for _ in range(n)]for n in [98,102,117,101,136,123,118,119,113]];p=default(encrypt(text,w,q),[b[:n]for b,n in zip(text,SHAPE)]);kind='fresh1030';write(G/f'answers/soundness{i}.json',dict(w=w,q=q,text=text))
  p.update(dom=[list(range(27))for _ in range(4)],cap=60);x=call('truth'+str(i),p);index=0
  for v in w:index=27*index+v
  assert index in x['summary']['survivor_ids'],('FALSE_DEATH',i,index)
  truths.append(dict(case=i,kind=kind,true_keyword=index,surviving_keywords=len(x['summary']['survivor_ids']),call=x))
 write(R/'SOUNDNESS1030.json',dict(status='PASS',reduced=rows,truths=truths,faults=faults,controls=12,true_keyword_survives='10/10',faults_caught='3/3',proof='Every binding is forced by a crib or a previously named card. Card sites are injective. Repeated propagation follows deterministic legal actions. Empty frontier intersections are necessary contradictions. No later assignment can repair such a contradiction. Therefore every dead root has no complete puzzle key. The converse is asserted only for these finite controls, never general survivor completeness.',no_eye_read=True))
 clock('stage1_soundness_complete',reduced=12,truths=10,faults=3)
except Exception as e:
 write(R/'SOUNDNESS1030.json',dict(status='FAIL_STOP',error=repr(e),reduced=rows,truths=truths,faults=faults));raise
