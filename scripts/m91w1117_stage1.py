"""Controls for the exact whole-ciphertext puzzle key census."""
from m91w1117_sources import *
PRIOR=['CUBIC_JUMP','BITREVERSE_JUMP','GRAY_JUMP']
def main():
 clock('stage1_before');assert (R/'SOUNDNESS1117.md').exists()
 build();subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/m91w1117_census.cpp'),'-o',str(G/'census')],check=True)
 language();admitted=read(R/'PINS1117.json')['admitted'];models=[m for m in admitted if m not in PRIOR];rows=[];faults=[]
 try:
  for r,m in enumerate(models):
   seed=1117100000+100*r;rng=random.Random(seed);n=5;A=2;switch=3
   pt=[[rng.randrange(A) for _ in range(k)] for k in [11,12,13]];q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);ct=encode(m,q,pt,sig,n,A,switch)
   expected=brute(m,ct,[],n,A,switch,0)
   obj,call=solve(m,ct,f'reduced_{m}',n=n,A=A,switch=switch,cap=30)
   cp=invert(m,ct,f'reduced_cp_{m}',hits=[],n=n,A=A,switch=switch,cap=30)
   assert obj['status']==cp['status']=='COMPLETE'
   assert keyset(obj,ct)==keyset(cp,ct)==expected,(m,len(expected),obj['accepted_keys'],cp['accepted_keys'])
   assert obj['accepted_keys']==cp['accepted_keys']==len(expected)
   red=G/f'controls/reduced_{m}.json';write(red,dict(model=m,seed=seed,n=n,A=A,switch=switch,plaintext=pt,q=q,naming=sig,ciphertext=ct))
   seed2=1117110000+100*r;rng=random.Random(seed2);q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L]
   ct=encode(m,q,pt,sig);assert physical_literal(m,q,pt,sig)==ct and literal_decode(m,q,ct,sig)==pt
   full=G/f'controls/full_{m}.json';write(full,dict(model=m,seed=seed2,q=q,naming=sig,plaintext=pt,ciphertext=ct))
   fo,fc=solve(m,ct,f'full_{m}',cap=30)
   assert fo['status']=='COMPLETE' and fo['accepted_keys']>0
   true_found=False
   with (ROOT/fc['all_keys']['path']).open() as f:
    for line in f:
     w=json.loads(line);assert physical_literal(m,w['key'],w['text'],w['naming'])==ct
     true_found|=w['key']==q and w['naming']==sig and w['text']==pt
   assert true_found
   row=dict(model=m,status='PASS',reduced=dict(artifact=pin(red),all_permutations=math.factorial(n),all_resets=n,keys=len(expected),native=call,cp_keys=cp['accepted_keys'],sets_equal=True),full=dict(artifact=pin(full),characters=1027,supplied_key_exact=True,true_key_in_census=true_found,native=fc));rows.append(row)
   if r<4:
    b=r;t=5+3*r;bad=copy.deepcopy(ct);bad[b][t+1]=bad[b][t]
    proof=dict(before_solver=True,body=b,clocks=[t,t+1],same_identity_chart=t+1<49,nonzero_steps=all(0<d<83 for d in steps(m)),injective_naming=True,argument='Equal glyphs in one bijective chart give equal coordinates; no allowed step is zero.')
    assert proof['same_identity_chart'] and proof['nonzero_steps']
    fault=G/f'controls/fault_{m}.json';write(fault,dict(ciphertext=bad,proof=proof))
    fobj,fcall=solve(m,bad,f'fault_{m}',cap=30);assert fobj['status']=='COMPLETE' and fobj['accepted_keys']==0
    faults.append(dict(model=m,premise=proof,artifact=pin(fault),call=fcall))
   clock('stage1_recipe_control_complete',model=m,keys=fo['accepted_keys'])
  replays=[];pilot=read(ROOT/'results/marathon91_1114_20261106/PILOT1114.json')
  for row in pilot['cases']:
   ct=read(ROOT/row['plant']['path'])['ciphertext'];obj,call=solve(row['model'],ct,f'replay1114_{row["model"]}_{row["i"]}',cap=30,score=True)
   assert obj['status']=='COMPLETE' and obj['accepted_keys']==27
   replays.append(dict(model=row['model'],case=row['i'],expected=27,call=call))
  write(R/'CONTROLS1117.json',dict(status='PASS',new_recipes=13,reduced_comparisons=13,full_supplied_key=13,proven_faults=faults,rows=rows,replays1114=replays,repairs=['Inherited switch-edge repair retained. Native now enumerates all unobserved full-naming completions and streams every key. CP reference constrains every physical edge with passage equations off.'],no_Eye_read=True))
 except Exception as e:
  write(R/'CONTROLS1117.json',dict(status='FAILED_CONTROL',error=repr(e),rows=rows,faults=faults,no_Eye_read=True));raise
 clock('stage1_complete',reduced=13,full=13,faults=len(faults),replays=len(replays));checkpoint('stage1 whole census soundness and independent controls')
if __name__=='__main__':main()
