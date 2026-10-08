"""Full postfirst rank-histogram adjacent-swap search on reused synthetic controls."""
from datetime import datetime,timezone
import hashlib,json,os,subprocess,sys,random
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[2]
CONTROLS=ROOT/'results/insertion_fullcoverage_side_v1/CONTROLS.json';SELECTIONS=ROOT/'results/insertion_fullcoverage_side_v1/SELECTIONS.json'
SEARCH_SOURCE=ROOT/'results/insertion_support_search_v3/search.cpp';SEARCH_RUN=ROOT/'results/insertion_support_search_v3/run.py';EXACT_SOLVER=ROOT/'results/fixed_insertion_exact_v2/solver.py'
CLANG=Path(r'C:/Program Files/LLVM/bin/clang++.exe');IDS=list(range(6));M=[20,20,26,26,30,30];SEEDS=[2026100930+i for i in IDS]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,obj):
 with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:json.dump(obj,f,indent=2);f.write('\n')
def preflight_rank():
 rng=random.Random(2026100929);N=11;pivot=5;side={x:x%2 for x in range(N) if x!=pivot};orders=[[x for x in range(N) if x!=pivot and side[x]==q] for q in (0,1)];ev=[];fixed=[0]*83
 for _ in range(17):fixed[rng.randrange(83)]+=1
 for q in (0,1):
  labs=[x for x in range(N) if x!=pivot and side[x]==q]
  for _ in range(10):
   emitted={pivot};seq=labs[:];rng.shuffle(seq)
   for target in seq[:rng.randrange(1,len(seq)+1)]:
    if target not in emitted:ev.append((target,q,[x for x in labs if x not in emitted]));emitted.add(target)
 def current():
  pos={x:i for q in (0,1) for i,x in enumerate(orders[q])};return [sum(pos[x]<pos[t] for x in U) if q==0 else 82-sum(pos[x]<pos[t] for x in U) for t,q,U in ev]
 def score(hist,m):
  a=sorted(hist,reverse=True);return sum(a)-sum(a[:m])+.01*sum(v>0 for v in hist)
 checks=0
 for q in (0,1):
  for j in range(len(orders[q])-1):
   a,b=orders[q][j:j+2];old=current();upd=old[:]
   for i,(t,qq,U) in enumerate(ev):
    other=b if t==a else a
    if qq==q and t in (a,b) and other in U:upd[i]+=(1 if t==a else -1)*(1 if q==0 else -1)
   orders[q][j],orders[q][j+1]=orders[q][j+1],orders[q][j];fresh=current();assert upd==fresh
   h=fixed[:]
   for r in fresh:h[r]+=1
   assert abs(score(h,4)-(sum(h)-sum(sorted(h,reverse=True)[:4])+.01*sum(v>0 for v in h)))<1e-9
   orders[q][j],orders[q][j+1]=orders[q][j+1],orders[q][j];checks+=1
 return {'status':'PASS','generated_tiny_N':N,'variable_events':len(ev),'fixed_repeat_events':sum(fixed),'adjacent_swap_checks':checks,'literal_recompute_match':True,'independent_sorted_objective_checked':True}
def main():
 pins={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [Path(__file__),OUT/'search.cpp',CONTROLS,SELECTIONS,SEARCH_SOURCE,SEARCH_RUN,EXACT_SOLVER]}
 menu={'case_indices':IDS,'N':83,'k':41,'m':M,'seeds':SEEDS,'restarts':8,'proposals_per_restart':100000,'temperature':'6*(1/120)^(step/99999)','move':'uniform random adjacent swap within one supplied side order','objective':'all postfirst events: total - top-m rank-bin counts + 0.01 occupied bins; fixed repeated-event counts initialized from selected sidebits and solver.exprs; variable first-occurrence events updated by local adjacent swap'}
 save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,'menu':menu,'scope':'Fresh corrected synthetic-only attempt. Reused positive controls and side selections are calibrations, not blinded. Only ciphers,m,selected sidebits enter search; no truth deck/key/plaintext input. Failure is UNKNOWN; not exclusion or language decode.'})
 tmp=OUT/'compiler_tmp';tmp.mkdir(exist_ok=True);env=dict(os.environ,TEMP=str(tmp),TMP=str(tmp))
 cp=subprocess.run([str(CLANG),'-std=c++17','-O2',str(OUT/'search.cpp'),'-o',str(OUT/'search.exe')],capture_output=True,text=True,env=env)
 save('COMPILE.json',{'returncode':cp.returncode,'stdout':cp.stdout,'stderr':cp.stderr})
 if cp.returncode:raise RuntimeError('compile failed; preserve attempt')
 st=subprocess.run([str(OUT/'search.exe'),'--selftest'],capture_output=True,text=True)
 if st.returncode:save('SELFTEST_FAILURE.json',{'returncode':st.returncode,'stdout':st.stdout,'stderr':st.stderr});raise RuntimeError('Fenwick/reference selftest failed')
 pycheck=preflight_rank();assert pycheck['status']=='PASS'
 save('PREFLIGHT.json',{'cpp_fenwick_vs_independent_sort':st.stdout.strip(),'cpp_selftest_returncode':st.returncode,'rank_incremental_and_fixed_histogram_check':pycheck})
 save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,'menu':menu,'executable_sha256':sha(OUT/'search.exe'),'allowed_input_fields':['CONTROLS.json[index,m,ciphers]','SELECTIONS.json[selections[index].bits]'],'truth_fields_read_before_all_selections_frozen':False,'preflight_sha256':sha(OUT/'PREFLIGHT.json')})
 # In SELECTIONS side bits, 0 denotes left and 1 denotes right; solver.exprs uses L=1 for left, so complement for affine rank evaluation. Search inputs contain only ciphers, m, and the selected side-bit-derived events/counts.
 import importlib.util
 spec=importlib.util.spec_from_file_location('fixed_solver',EXACT_SOLVER);solver=importlib.util.module_from_spec(spec);spec.loader.exec_module(solver)
 controls=json.loads(CONTROLS.read_text(encoding='utf-8'));sels=json.loads(SELECTIONS.read_text(encoding='utf-8'))['selections'];bits_by={s['index']:s['bits'] for s in sels}
 for ix,m,seed in zip(IDS,M,SEEDS):
  c=controls[ix];ciphers=c['ciphers'];bits=bits_by[ix];assert c['m']==m and len(bits)==82 and sum(bits)==41
  pivot=ciphers[0][0];labels=sorted(set(range(83))-{pivot});side={x:bits[j] for j,x in enumerate(labels)};fixed=[0]*83;events=[]
  for cipher in ciphers:
   assert cipher[0]==pivot;labs,forms=solver.exprs(cipher,83);L={lab:1-bits[j] for j,lab in enumerate(labs)};emitted={pivot}
   for t,target in enumerate(cipher[1:],1):
    form=forms[t]
    if target not in emitted:
     assert form is None, f'first event unexpectedly fixed at case {ix}'
     q=side[target];U=[x for x in labels if side[x]==q and x not in emitted];events.append((target,q,U));emitted.add(target)
    else:
     assert form is not None, f'repeated event missing affine formula case {ix}'
     a,coef=form;r=a+sum(v*L[x] for x,v in coef.items());assert 0<=r<83
     fixed[r]+=1
  assert sum(fixed)+len(events)==sum(len(b)-1 for b in ciphers)
  inp=OUT/f'case_{ix}_input.txt'
  with inp.open('x',encoding='ascii',newline='\n') as f:
   f.write(f'83 41 {m} {len(events)} {sum(fixed)} {pivot}\n');f.write(' '.join(map(str,fixed))+'\n')
   for target,q,U in events:f.write(f'{target} {q} {len(U)} '+' '.join(map(str,U))+'\n')
  out=OUT/f'case_{ix}_selection.json';cp=subprocess.run([str(OUT/'search.exe'),str(inp),str(seed),str(out),'8'],capture_output=True,text=True)
  if cp.returncode:save(f'case_{ix}_FAILURE.json',{'returncode':cp.returncode,'stdout':cp.stdout,'stderr':cp.stderr});raise RuntimeError(f'optimizer failed case {ix}')
  sel=json.loads(out.read_text(encoding='utf-8'));sel.update({'case_index':ix,'m':m,'seed':seed,'fixed_repeated_events':sum(fixed),'variable_first_events':len(events),'full_postfirst_events':sum(fixed)+len(events),'input_sha256':sha(inp),'optimizer_output_sha256':sha(out),'scope':'Optimizer sees fixed repeated rank counts and first-occurrence side/order event constraints only; no planted truth fields.'})
  save(f'case_{ix}_selection_frozen.json',sel)
  # Literal replay validates every postfirst event rank, not merely variable first occurrences.
  post=sel['left_order']+[pivot]+list(reversed(sel['right_outer_to_inner_order']));lit=[0]*83
  for cipher in ciphers:
   deck=post[:]
   for t,target in enumerate(cipher):
    r=deck.index(target)
    if t>0:lit[r]+=1
    card=deck.pop(r);deck.insert(41,card);assert card==target
  assert lit==sel['rank_histogram'],f'full histogram mismatch in case {ix}'
 rows=[]
 for ix,m in zip(IDS,M):
  sel=json.loads((OUT/f'case_{ix}_selection_frozen.json').read_text());rows.append({'case_index':ix,'m':m,'objective_full906':sel['objective'],'full_postfirst_events':sel['full_postfirst_events'],'occupied_rank_bins':sel['occupied_bins'],'support_le_m':sel['occupied_bins']<=m,'literal_full_histogram_match':True,'selection_sha256':sha(OUT/f'case_{ix}_selection_frozen.json')})
 save('RESULT.json',{'status':'COMPLETED_CORRECTED_SYNTHETIC_EXPLORATION','cases':rows,'decision':'Objective includes every postfirst event. Results are reused-control calibration and do not establish decoder recovery or decoded language.'})
 print(json.dumps(rows))
if __name__=='__main__':main()
