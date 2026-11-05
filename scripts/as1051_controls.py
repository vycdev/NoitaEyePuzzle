from as1051_run import *
def exhaustive(p):
 result=set()
 for w in itertools.product(*p['domains']):
  for q in itertools.permutations(range(p['n'])):
   try:
    text,_=physical(p['n'],p['a'],list(w),list(q),ct=p['ct'])
   except ValueError:continue
   if all(t[:len(c)]==c for t,c in zip(text,p['cr'])):result.add((w,q))
 return result
def main():
 clock('stage1_controls_start');sets=[];full=[];faults={};allcalls=[]
 for i in range(12):
  path=locate(f'results/language_naming_1013_20261104/generated/inputs/control_lds_tiny{i}.in');p=packet995(path);p.update(cap=15,limit=100000,en=1,seed=1051100000+i)
  expected=exhaustive(p);rows=[]
  for arm in [1,6]:
   out,r=Worker(2,7).solve(f'control_v2_tiny{i}_a{arm}',p,arm);allcalls.append(r);assert signature(out)==expected,(i,arm,len(expected),len(signature(out)));assert r['summary']['status']in['EMPTY','EXHAUSTIVE'];rows.append(dict(arm=arm,keys=len(expected),complete_answer_set_equal=True))
  # Reordered roots preserve the complete finite answer set as well.
  order=G/f'inputs/tiny{i}_order.txt';order.write_text('3\n2\n1\n0\n');out,r=Worker(2,7,prior=order).solve(f'control_tiny{i}_prior',p,6);allcalls.append(r);assert signature(out)==expected
  sets.append(dict(case=i,independent_exhaustive_keys=len(expected),arms=rows,root_reordering_same=True))
  if i==0:
   assert expected;truth=next(iter(expected));mut=dict(p,domains=[[1-truth[0][0]],*p['domains'][1:]])
   out,r=Worker(2,7).solve('fault_dropped_root',mut,1);allcalls.append(r);faults['dropped_root']=signature(out)!=(expected) and signature(out)=={z for z in expected if z[0][0]in mut['domains'][0]}
 for i in range(4):
  rng=random.Random(1051200000+i);pt=[[rng.randrange(27)for _ in range(n)]for n in L];w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);ct=physical(83,27,w,q,text=pt)[1]
  p=default(ct,[[]for _ in L],cap=10);p.update(domains=[[z]for z in w],q=q)
  for arm in [1,6]:
   out,r=Worker().solve(f'control_full{i}_a{arm}',p,arm);allcalls.append(r);hs=[h for h in out if h['type']=='witness'];assert len(hs)==1 and verify(hs[0],p)==pt
  full.append(dict(case=i,characters=1027,exact_independent_physical_truth=True,arms=[1,6]))
  if i==0:
   bad=q[:];bad[0]=bad[1]
   try:physical(83,27,w,bad,text=pt)
   except ValueError:faults['nonbijective_naming']=True
   faults['missing_reset']=physical(83,27,w,q,text=pt,reset=False)[1]!=ct
 assert len(faults)==3 and all(faults.values()),faults
 # Reproduce a pinned1019 fresh gate success with P1's unchanged two stages.
 p=read(locate('results/hybrid_naming_1019_20261104/generated/inputs/gate_A27_p0_plant.json'))
 hs,calls,first=portfolio('control_gate1019__P1',p,'P1',300);allcalls+=calls
 ans=read(locate('results/hybrid_naming_1019_20261104/generated/answers/gate_A27_p0.json'));assert len(hs)==1 and verify(hs[0],p)==ans['text']
 oldpath=locate('results/hybrid_naming_1019_20261104/generated/outputs/gate_A27_p0_plant_anneal.jsonl');old=[json.loads(z)for z in oldpath.read_text().splitlines()];oldw=next(z for z in old if z['type']=='witness')
 assert signature(hs)==signature([oldw]);assert hs[0]['evaluations_at_emit']==oldw['evaluations_at_emit']
 write(R/'CONTROLS1051.json',dict(status='PASS',reduced=sets,faults=faults,full_size=full,pinned1019_replay=dict(exact=True,same_key=True,same_evaluations=True,evaluations=hs[0]['evaluations_at_emit'],first_seconds=first,old_output=pin(oldpath)),call_count=len(allcalls),output_seal=[c['output']for c in allcalls],tiny_scope='RX exact enumeration fallbackN<=7 validates legality/completeness only; no stochastic recovery claim',P1_policy='unchanged1019; added output-only diagnostics; gate witness/evaluation count reproduce'))
 clock('stage1_controls_complete')
if __name__=='__main__':
 try:main()
 except Exception as e:
  write(R/'CONTROLS1051.json',dict(status='FAILED_CONTROL',error=repr(e)));raise
