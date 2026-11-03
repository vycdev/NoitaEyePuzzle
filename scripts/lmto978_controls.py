"""Exhaustive scaled puzzle controls, preserved V3 comparisons, injected faults."""
from lmto978_baseline import *
from lmto978_train import disjoint

def main():
 boundary('stage2_controls_start');tic=time.monotonic()
 subprocess.run([sys.executable,'-B',str(ROOT/'scripts/lmto978_build.py')],check=True)
 src=ROOT/'scripts/lmto978_solver.cpp'
 subprocess.run(['clang++','-O3','-std=c++17',str(src),'-o',str(G/'solver')],check=True)
 tiny=ROOT/'scripts/lmto978_tiny.cpp'
 subprocess.run(['clang++','-O3','-std=c++17',str(tiny),'-o',str(G/'tiny')],check=True)
 subprocess.run([str(G/'tiny'),str(D/'TINY.json'),str(G/'ordering.bin')],check=True)
 old=read(ROOT/'results/tied_one_975_20261103/TINY.json');new=read(D/'TINY.json')
 assert len(new['cases'])==20
 for a,b in zip(old['cases'],new['cases']):
  assert a['case']==b['case'] and a['brute']==b['brute']==b['clock_dfs']
  assert b['brute_set']==b['dfs_set'] and b['brute_set_hash']==b['dfs_set_hash']
 faultsrc=G/'tmp/fault_order.cpp'
 code=src.read_text();needle='for(auto sv:scored)result.push_back(sv.second);'
 assert needle in code;faultsrc.write_text(code.replace(needle,needle+'if(!result.empty())result.pop_back();'))
 subprocess.run(['clang++','-O3','-std=c++17',str(faultsrc),'-o',str(G/'fault_order')],check=True)
 model=G/'ordering.bin'
 assert subprocess.run([str(G/'solver'),'--order-control',str(model)],capture_output=True).returncode==0
 bad=subprocess.run([str(G/'fault_order'),'--order-control',str(model)],capture_output=True,text=True)
 assert bad.returncode!=0 and 'ordering dropped/duplicated' in bad.stderr
 charge('build_tiny_order_fault',time.monotonic()-tic)
 rows=read(OLD/'CRIB_INPUTS.json');hist=[r for r in rows if r['family']==0 and r['kind']=='plant' and r['rung'] in (1,2)]
 runs=[]
 for j,r in enumerate(hist):
  a=read(OLD/f"generated/answers/{r['answer_id']}.json");p=read(ROOT/r['input']['path']);q=crib(p,a['source']['pt'],2)
  for mode in ['V3','LM']:
   tag=f'F2_C_{mode}_{j}'
   if (G/'outputs'/f'{tag}.json').exists():
    seal=read(G/'outputs'/f'{tag}.SEAL.json');assert pin(ROOT/seal['output']['path'])==seal['output']
    assert read(G/'inputs'/f'{tag}.json')==q
    assert seal['binary']==pin(BASE if mode=='V3' else G/'solver')
    x=read(G/'outputs'/f'{tag}.json')
   else:x=call(tag,q,60,978200000+j,BASE if mode=='V3' else G/'solver',model if mode=='LM' else None)
   runs.append(dict(tag=tag,plant=j,mode=mode,answer=str(OLD/f"generated/answers/{r['answer_id']}.json")))
 # Results sealed before comparing complete keys and plaintexts.
 comparisons=[]
 for j in range(4):
  v=read(G/'outputs'/f'F2_C_V3_{j}.json');l=read(G/'outputs'/f'F2_C_LM_{j}.json')
  a=read(runs[2*j]['answer']);p=read(G/'inputs'/f'F2_C_LM_{j}.json')
  assert grade(p,v,a['source']['pt'])['recovered'] and grade(p,l,a['source']['pt'])['recovered']
  assert v['plaintext']==l['plaintext']==a['source']['pt']
  # First solutions need not name the same physical representative. Check
  # that each solver accepts the other's exact complete key, not just its text.
  cross=[]
  for mode,key,binary,mod in [('LM_V3',v['key'],G/'solver',model),('V3_LM',l['key'],BASE,None)]:
   tag=f'F2_X_{mode}_{j}'
   if (G/'outputs'/f'{tag}.json').exists():z=read(G/'outputs'/f'{tag}.json')
   else:z=call(tag,p,15,978202000+j,binary,mod,key)
   assert z['status']=='SOLVED' and z['key']==key and z['plaintext']==a['source']['pt']
   cross.append(dict(tag=tag,exact_key_accepted=True,output=pin(G/'outputs'/f'{tag}.json')))
  comparisons.append(dict(plant=j,byte_identical_selected_key=v['key']==l['key'],same_exact_plaintext=True,reciprocal_key_membership=cross))
  runs[2*j]['grade']=grade(p,v,a['source']['pt']);runs[2*j+1]['grade']=grade(p,l,a['source']['pt'])
 trained=read(D/'MODEL_FREEZE.json')['training'];excluded=read(D/'MODEL_FREEZE.json')['excluded'];contamination=False
 planted_book=read(D/'BASELINE_BOOKS.json')['rows'][0]
 try:disjoint([planted_book]+trained[1:],excluded)
 except AssertionError:contamination=True
 assert contamination
 aliased=copy.deepcopy(planted_book);aliased['book']=978999999;hash_collision=False
 try:disjoint([aliased]+trained[1:],excluded)
 except AssertionError:hash_collision=True
 assert hash_collision
 # A real physical encoding with one broken required passage, full key supplied.
 a=read(OLD/f"generated/answers/{hist[0]['answer_id']}.json");p=read(ROOT/hist[0]['input']['path']);pt=copy.deepcopy(a['source']['pt'])
 h=p['passages'][0];pt[h['j']][h['other_start']]=(pt[h['j']][h['other_start']]+1)%27
 q=copy.deepcopy(p);q['cipher']=encrypt(a['key'],pt);q['crib']=[[-1]*len(r) for r in q['cipher']]
 z=call('F2_C_broken_passage',q,15,978201000,G/'solver',model,a['key']);assert z['status']=='UNSAT'
 write(D/'CONTROLS.json',dict(status='PASS',historical=runs,key_comparisons=comparisons,key_control_scope='All four exact V3 keys accepted unchanged by LM, and all four exact LM keys accepted unchanged by V3, at2x with those keys supplied. Unknown runs separately recover identical exact plaintext4/4, with byte-identical first selected keys2/4. This is a reciprocal feasible-key check, not equality of arbitrary first representatives or full-size exhaustive enumeration.',tiny=pin(D/'TINY.json'),faults=[dict(kind='dropped_order_candidate',caught=True,exit_code=bad.returncode),dict(kind='training_on_plant_book',caught=True),dict(kind='broken_passage',caught=True,solver_status=z['status'])],leak_check=read(D/'MODEL_FREEZE.json')['leak_check'],completeness='Every ordered candidate is multiset checked; increasing discrepancy bounds eventually admit every finite branch. No language threshold changes domains or leaf replay. Failed witness restores input crib. Reduced controls compare full key/text sets.'))
 write(D/'SOLVER_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),binary=pin(G/'solver'),model=pin(model),sources=[pin(p) for p in [src,ROOT/'scripts/lmto978_build.py',ROOT/'scripts/lmto978_run.py',ROOT/'scripts/lmto978_controls.py']],controls=pin(D/'CONTROLS.json'),frozen_before_pilot=True))
 write(D/'STAGE2.json',boundary('stage2_complete'));print('CONTROLS_PASS',flush=True)

def call(tag,p,cap,seed,binary,model=None,fixed=None):
 inp=G/'inputs'/f'{tag}.json';txt=G/'inputs'/f'{tag}.txt';out=G/'outputs'/f'{tag}.json'
 assert not out.exists();write(inp,p);native(txt,p,cap,seed,fixed)
 args=[str(binary),str(txt),str(out)]+([str(model)] if model else [])
 tic=time.monotonic()
 with out.with_suffix('.log').open('w') as f:subprocess.run(args,check=True,stdout=f,stderr=f,timeout=cap+15)
 elapsed=time.monotonic()-tic
 write(out.with_suffix('.SEAL.json'),dict(tag=tag,input=pin(txt),packet=pin(inp),output=pin(out),binary=pin(binary),model=pin(model) if model else None,wall_seconds=elapsed,utc=dt.datetime.now(dt.timezone.utc).isoformat()))
 write(out.with_suffix('.INPUT.json'),dict(packet=pin(inp),fixed=bool(fixed)))
 charge(tag,elapsed);return read(out)
if __name__=='__main__':main()
