from cn1047_common import *
def diag(rec):
 return next(x for x in map(json.loads,Path(rec['output']['path']).read_text().splitlines())if x.get('naming_diagnostics'))
def controls():
 clock('stage1_controls_start');reduced=[];faults={};truths=[];sample=None
 for i in range(12):
  rng=random.Random(1047100000+i);n=6;a=2;w=[rng.randrange(a)for _ in range(4)];q=list(range(n));rng.shuffle(q);text=[[rng.randrange(a)for _ in range(6+b)]for b in range(3)];ct=enc(text,w,q,n,a)
  if i%4==3:ct[2][-1]=(ct[2][-1]+1)%n
  p=dict(n=n,a=a,base=a,cap=5,limit=1000000,mode=1,fault=0,skip=-1,dom=[list(range(a))for _ in range(4)],q=[-1]*n,ct=ct,cr=[t[:2]for t in text])
  expected=brute(p);checks=[]
  for alg,arm in [(1,5),(2,4)]:
   hs,r=call(f'control_tiny{i}_alg{alg}',p,arm,1047110000+i,False,extra=[alg,12,1]);assert keyset(hs)==expected and r['summary']['exhaustive'],('REDUCED_SET_MISMATCH',i,alg,len(hs),len(expected),r)
   checks.append(dict(algorithm=alg,call=r));d=diag(r);assert d['forced_guard_failures']==0
  reduced.append(dict(case=i,keys=len(expected),nominal_keys=16*math.factorial(6),set_sha256=hashlib.sha256(repr(sorted(expected)).encode()).hexdigest(),checks=checks))
  if not expected:continue
  if sample is None:sample=p
  for f,label in [(3,'wrong_action'),(10,'dropped_forced_name'),(11,'overstrong_beam_prune')]:
   if label in faults:continue
   hs,r=call(f'control_fault{f}_tiny{i}',dict(p,fault=f),4,1047120000+i,False,extra=[2,12,1]);different=keyset(hs)!=expected
   if different:faults[label]=dict(caught=True,case=i,expected=len(expected),observed=len(hs),call=r,diagnostics=diag(r))
 assert len(faults)==3,('UNCHECKED_FAULTS',faults)
 write(G/'finite_reference.json',sample)
 # Full-size supplied-key truth is a physical emission control for both charts.
 fi=next(c for c in read(ROOT/'results/finnish_cl_1041_20261105/GATE_INPUT_SEAL1041.json')['calls']if c['name']=='gate_positive1')
 cases=[(read(G/'witness_packet.json'),None)]
 cases.append((read(locate(fi['packet']['path'])),read(locate(fi['answer']['path']))))
 for i,(p,ans)in enumerate(cases):
  if ans is None:
   # Use the separate physical oracle to build a new known full-size key.
   rng=random.Random(1047130000+i);q=list(range(p['n']));rng.shuffle(q);w=[rng.randrange(p['a'])for _ in range(4)];text=[[rng.randrange(p['a'])for _ in row]for row in p['ct']];ans=dict(q=q,w=w,text=text);p=dict(p,ct=enc(text,w,q,p['n'],p['a']))
  p=dict(p,q=ans['q'],dom=[[v]for v in ans['w']],cr=ans['text'],cap=5,limit=1,mode=0)
  for alg in (1,2):
   hs,r=call(f'control_truth{i}_alg{alg}',p,4,1047130000+i,True,extra=[alg,12,1]);assert len(hs)==1 and hs[0]['text']==ans['text'];truths.append(r)
 # Exact RNG/evaluation reduction, independently compiled original policy.
 p=read(G/'witness_packet.json');p.update(cap=30)
 hs,ref=call('control_baseline_witness',p,4,1047140000,True,'baseline')
 hr,rr=call('control_one_replica_witness',p,4,1047140000,True,extra=[1,1,0])
 assert hs and keyset(hs)==keyset(hr)and ref['summary']['anneal_evaluations']==rr['summary']['anneal_evaluations'],('BASELINE_REDUCTION',ref,rr)
 write(R/'CONTROLS1047.json',dict(status='PASS',reduced_sets=12,complete_nominal_keys=12*16*math.factorial(6),reduced=reduced,truths=truths,faults=faults,reduction=dict(original=ref,one_replica=rr,same_witness=True,same_evaluations=True),finite_A_completion='Actual replica-exchange proposals followed by the retained exact LDS enumerator on tiny mode1; not a claim that stochastic samples enumerate every key',finite_B_completion='All beam candidates retained up to1000000states on tiny mode1; no exact fallback; same physical closure as cappedB',emission_rule='Independent physical encrypter checks every nonfault emission; faults compared against physical complete sets'))
 clock('stage1_controls_complete',reduced_sets=12,faults=3,truths=len(truths),reduction_evaluations=rr['summary']['anneal_evaluations'])
if __name__=='__main__':
 try:controls()
 except Exception as e:
  write(R/'CONTROLS1047.json',dict(status='FAILED_CONTROL',exception=repr(e)));raise
