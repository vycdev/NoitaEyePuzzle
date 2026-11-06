"""Whole reduced key sets, supplied-key checks, faults and passage ablation."""
from m91_1114_sources import *
MODELS=['CUBIC_JUMP','BITREVERSE_JUMP','GRAY_JUMP']
def main():
 clock('stage2_controls_before');rows=[]
 for mi,m in enumerate(MODELS):
  reduced=[];full=[];faults=[]
  for case in range(8):
   seed=1114100000+100*mi+case;rng=random.Random(seed);n=5 if case<4 else 7;A=2 if n==5 else 3;switch=3
   pt=[[rng.randrange(A) for _ in range(k)] for k in [8,9,10]]
   pt[1][5:8]=pt[0][4:7];q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);ct=encode(m,q,pt,sig,n,A,switch)
   hits=[] if case%4==0 else [dict(i=0,j=1,s=4,u=5,n=3)]
   if case%4==2:hits.append(dict(i=1,j=2,s=3,u=4,n=3))
   expected=brute(m,ct,hits,n,A,switch,0)
   obj,call=solve(m,ct,f'reduced_{m}_{case}',hits,n,A,switch,1,cap=30)
   check=invert(m,ct,f'reduced_cp_{m}_{case}',hits,n,A,switch,0,60)
   assert obj['status']==check['status']=='COMPLETE'
   assert keyset(obj,ct)==keyset(check,ct)==expected,(m,case,obj['accepted_keys'],check['accepted_keys'],len(expected))
   assert all(physical_literal(m,w['key'],w['text'],w['naming'],n,A,switch)==ct for w in obj['witnesses'])
   artifact=G/f'controls/reduced_{m}_{case}.json';write(artifact,dict(seed=seed,n=n,A=A,switch=switch,plaintext=pt,q=q,naming=sig,ciphertext=ct,hits=hits))
   reduced.append(dict(case=case,seed=seed,n=n,A=A,all_namings=math.factorial(n),all_resets=n,consistent_keys=len(expected),sets_equal=True,artifact=pin(artifact),native=call,cp=dict(status=check['status'],equation_candidates=check['raw_equation_keys'],legal_keys=check['accepted_keys'])))
  for case in range(4):
   seed=1114110000+100*mi+case;rng=random.Random(seed);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig)
   pt=[[rng.randrange(27) for _ in range(k)] for k in L]
   if case==0:
    # Deliberately legal same-glyph switch edge: this caught the inherited
    # constant-chart adapter's unsound blanket double rejection.
    witness=next((u,a,(u+d)%83) for u in range(83) for a,d in enumerate(steps(m)) if chart(m,1)[(u+d)%83]==u)
    u,a,v=witness;q=(u-sum(steps(m)[x] for x in pt[1][:49]))%83;pt[1][49]=a
   ct=encode(m,q,pt,sig);assert physical_literal(m,q,pt,sig)==ct
   assert literal_decode(m,q,ct,sig)==decode(m,q,ct,sig)==pt
   if case==0:assert ct[1][48]==ct[1][49]
   path=G/f'controls/full_{m}_{case}.json';write(path,dict(model=m,seed=seed,q=q,naming=sig,plaintext=pt,ciphertext=ct))
   obj,call=solve(m,ct,f'full_control_{m}_{case}',hits=[],eqmode=0,cap=30)
   assert obj['status']=='COMPLETE' and obj['accepted_keys']>0,(m,case,call)
   full.append(dict(case=case,artifact=pin(path),characters=sum(L),exact_supplied_key=True,legal_switch_double=case==0,native=call))
  for case,(b,t) in enumerate([(0,0),(1,12),(2,20),(4,30)]):
   ct=read(G/f'controls/full_{m}_{case}.json')['ciphertext'];bad=copy.deepcopy(ct);bad[b][t+1]=bad[b][t]
   premise=dict(before_solver=True,body=b,clocks=[t,t+1],both_before_chart_switch=True,all_steps_nonzero=all(0<d<83 for d in steps(m)),bijection=True,consequence='A repeated glyph in the same chart has equal register coordinates, contradicting a nonzero source step for every key.')
   assert t+1<49 and premise['all_steps_nonzero']
   obj,call=solve(m,bad,f'fault_{m}_{case}',hits=[],eqmode=0,cap=30)
   assert obj['status']=='COMPLETE' and obj['accepted_keys']==0
   faults.append(dict(premise=premise,call=call))
  rows.append(dict(model=m,reduced=reduced,full=full,faults=faults,status='NUMERICAL_CONTROLS_PASS'))
  clock('stage2_controls_model_complete',model=m)
 write(R/'CONTROLS1114.json',dict(status='NUMERICAL_CONTROLS_PASS',rows=rows,reduced_instances=24,full_supplied_key_plants=12,proven_faults=12,exhaustive_namings=sum(z['all_namings'] for r in rows for z in r['reduced']),definition='Reduced exact key sets compare independent literal full permutation/reset enumeration, the adapted native physical graph with passage equations, and CP-SAT passage/opening-first enumeration followed by literal full decode. Manual short hits are reduced constraint controls only; full-size calls always discover the frozen detector hits.',semantic_control='These numerical passes validate the conditional equation implementation. They do not establish detector-hit implies plaintext-copy, nor rescue the failed Stage1premise.',source_independence='Literal physical simulation and reduced inverse use fixed public chart/jump tables but share no production encode/decode/graph/CP logic.'))
 # Replay original engineering calls under the corrected switch adapter;
 # preserve every original output and receipt under its original label.
 replay=[]
 for m in ['QUINTIC','CUBIC_SORT']:
  x=read(G/f'dev_{m}.json');obj,call=solve(m,x['ciphertext'],f'corrected_development_{m}',hits=[],eqmode=0,cap=30)
  assert obj['status']=='COMPLETE' and obj['accepted_keys']>0
  replay.append(call)
 write(R/'ADAPTER_REPAIR1114.json',dict(status='FIXED_AND_REVALIDATED',original_source_commit='5483f40c6',fault='The inherited1085graph unconditionally rejected every adjacent same glyph. Nonlocal new charts can legally repeat a glyph across clock48/49. Both affected engineering counts of0are adapter failures, not model deaths.',repair='Intersect a unary self-edge predicate at the switch; retain exact impossibility of doubles within a constant chart. Add3deliberately legal full-size switch-double controls and complete reduced-set comparisons.',replays=replay,original_outputs_preserved=True,scientific_disposition='QUINTIC andCUBIC_SORT still fail the declared no-double design admission on their original draws; their true physical keys are legal. The source-copy equation counterexamples and no-Eye disposition are unchanged.'))
 clock('stage2_controls_complete');checkpoint('stage2 qualify exact key sets and repair switch-edge adapter')
if __name__=='__main__':main()
