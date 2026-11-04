"""Freeze, then run the fresh owner puzzle-recovery gate. No Eye reads."""
import sys;sys.dont_write_bytecode=True
from jb1008_campaign import *
def freeze():
 clock('stage5_freeze_before');lad=read(R/'LADDER1008.json');cells=[]
 for A in [27,30]:
  passing=[c['e']for c in lad['cells']if c['A']==A and c['shape']==188 and c.get('passed')]
  if passing:cells.append(dict(A=A,e=max(passing),shape=188,model='M61_A4'))
 frozen=dict(cells=cells,alphabet_order=[27,30],alphabets=ABC,shape=SHAPES[188],model='M61_A4; complete A*A keyword domain; free bijective83-card naming; nine933reset bodies',framing='drop c0; body lengths98,102,117,101,136,123,118,119,113; packet92163ee3; exact 933 forks',orthography_sha256=sha(ROOT/'results/tolerant_crib_1001_20261104/ORTHOGRAPHY1001.md'),orthography=CLASSES,positional_only=True,cap_seconds=60,witness_limit=10000,selection='lexicographically smallest complete(keyword,naming) emitted across all parent calls; no language score; positive cap counts only for a complete selected witness within cap',gate_plants=4,wrong_entries_per_plant=20,matched_structural_nulls_per_plant=2,gate_parent_calls_per_alphabet=252,gate_stage_deadline_from_task_start_seconds=10800,gate_rule='at least3/4 selected fulltexts correct>=1007/1027; every residual certified by both legal keys physically reencrypting all1027characters to identical ciphertext; if model plaintext unique then exact. Every wrong-entry and matched-null call exhaustive EMPTY. All outputs per alphabet sealed before opening answers. No retry.',gate_source='last4 disjoint reserved books per alphabet in SOURCES1008; new windows/keys; natural menu base crib is supplied unchanged, paid perturbations planted into the true crib before physical encryption; copied seams disclosed',error_law='e1 even plant: one random shared common-opening coordinate; odd plant: one random private coordinate per body. Every body pays exactly e; preserve fork inequalities. If e2 admitted: one shared plus one private per body. Free classes do not spend errors.',seeds=dict(gate='1008300000+100A+i',source='gate_seed+1000',errors='gate_seed+5000; disjoint from source+1000 and key+2000',null='1008400000+100A+4i+k',eye_null='1008900000+4j+i;j0A27,j1A30',eye_null_entries='1008910000+100j+i'),menus=dict(A27=dict(manifest='results/marathon72_1002_20261104/MENU1002.json',file=str(LANE3/'results/marathon72_1002_20261104/generated/menu_A27.json'),sha256=sha(LANE3/'results/marathon72_1002_20261104/generated/menu_A27.json'),real=1000,D1=1000,D2=100,order='frozen real thenD1 thenD2 order'),A30=dict(manifest='results/marathon68_980_20261103/MENU_INDEX980.json',manifest_sha256=sha(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json'),real=2000,decoy=200,order='frozen real then decoy order')),eye='Only after this alphabet passes. One read of published values at exact data/derived/messages.json, authenticated to933hash. Four certified unchanged904/759 Eye-parentnulls first, each consuming100 seeded real-menu entries, same e/orthography/shape/cap. All400negative calls must exhaust EMPTY before any actual Eye call. Then one serial tolerant frozen menu sweep per gated alphabet. No tuning to Eye values, added menu, source/score changes or retries. A complete key is separately reencrypted and full bodies inspected; candidate-only unless whole bodies readable; readable text stops all work for Tier2.',per_eye_arm_budget_seconds=1800,eye_arm_budget_includes='null construction,400null calls,one actual menu sweep; stop before a60s call if remaining arm allowance<60s; log untouched remainder in unsubmitted REQUEST_DRAFT_1008',task_budget='one worker, elapsed time conservatively charged to both awake and machine; <=200machine minutes and240awake minutes; reserve300seconds closeout; gate by180min,Eye by200min stricter machine cap',procedural_sealing='same executor; no OS-enforced or independent-human blindness',source_sha256=sha(R/'SOURCES1008.json'),engine_sha256=sha(ROOT/'scripts/jb1008_engine.cpp'),binary_sha256=sha(G/'engine'),tables=read(R/'BUILD1008.json')['tables'],scripts={str(p.relative_to(ROOT)):sha(p)for p in sorted((ROOT/'scripts').glob('jb1008_*.py'))if p.name not in ['jb1008_finish.py','jb1008_recount.py']})
 frozen['joint_bound']=dict(per_path_exact=True,shared_crib_forest=True,forest_allowance_seconds=8,expiry='UNKNOWN/admission to unchanged1006 consumer; never store a refutation',reuse='only consulted zero-cost assumptions and byte-identical consulted action rows',setup_overlap_extra_machine_seconds=EXTRA_MACHINE_SECONDS)
 frozen['candidate_review']='A returned real/decoy key ends that arm and pauses remaining arms for full-body inspection. Readable text stops for Tier2. After an explicit local non-readable review receipt, --resume-reviewed may start only not-yet-started gated alphabets using the sealed extracted packet; never a second published-value read or a repeated arm. Unfinished menus remain unsubmitted drafts.'
 write(R/'FREEZE1008.json',frozen)
 (R/'GATE1008.md').write_text('# Frozen owner recovery gate1008\n\n'+json.dumps(frozen,sort_keys=True,indent=2)+'\n')
 (R/'EYE_RUN1008.md').write_text('# Frozen tolerant Eye run1008\n\n'+json.dumps({k:frozen[k]for k in ['cells','joint_bound','candidate_review','model','framing','orthography','orthography_sha256','cap_seconds','witness_limit','selection','gate_rule','seeds','menus','eye','per_eye_arm_budget_seconds','eye_arm_budget_includes','task_budget','engine_sha256','binary_sha256','procedural_sealing']},sort_keys=True,indent=2)+'\n')
 clock('stage5_freeze_checkpoint',cells=cells)
def checkfreeze():
 f=read(R/'FREEZE1008.json');receipt=read(R/'FREEZE_PUSHED1008.json');assert receipt['pushed']and receipt['freeze_sha256']==sha(R/'FREEZE1008.json');assert not read(R/'FRESHNESS_CLOSE1008.json')['collisions'];assert sha(ROOT/'scripts/jb1008_engine.cpp')==f['engine_sha256']and sha(G/'engine')==f['binary_sha256'];assert sha(R/'SOURCES1008.json')==f['source_sha256']
 for p,h in f['scripts'].items():assert sha(ROOT/p)==h,('FROZEN_SCRIPT_CHANGED',p)
 return f
def truecrib(base,A,e,seed):
 _,edits=corrupt(base,A,e,seed);out=[r[:]for r in base];rng=random.Random(seed+77)
 for ed in edits:
  coords=ed['coordinates'];coordset={tuple(c)for c in coords};b,t=coords[0];old=base[b][t];allowed=[]
  for a in range(A):
   if not cost(old,a,A,True):continue
   trial=[r[:]for r in out]
   for c,u in coords:trial[c][u]=a
   if all(n>=len(trial[i])or n>=len(trial[j])or trial[i][n]!=trial[j][n]for i,j,n in TREE):allowed.append(a)
  assert allowed;new=rng.choice(allowed)
  for c,u in coords:out[c][u]=new
  ed.update(old=old,new=new)
 assert all(sum(cost(a,b,A,True)for a,b in zip(x,y))==e for x,y in zip(base,out));return out,edits

def gate():
 clock('stage5_gate_before');f=checkfreeze();src=read(R/'SOURCES1008.json');out=[]
 for cell in f['cells']:
  A,e=cell['A'],cell['e'];real,_=menus(A);books=[b for b in src['books']if b['A']==A][-4:];jobs=[];certs=[];answers=[]
  for i,book in enumerate(books):
   seed=1008300000+100*A+i;rng=random.Random(seed);idx=rng.randrange(len(real));known=crib(real[idx],A);actual,edits=truecrib(known,A,e,seed+5000);ans,ct=make('M61_A4',A,book['book'],actual,seed+1000);ans.update(hidden_index=idx,edits=edits,true_crib=actual,base_crib=known);ap=G/'answers'/f'GATE_A{A}_{i}.json';write(ap,ans);answers.append(dict(path=str(ap.relative_to(ROOT)),sha256=sha(ap)));indices=sorted(rng.sample([j for j in range(len(real))if j!=idx],20)+[idx]);parents=[(f'p{i}',ct)]
   for k in range(2):
    nul,cert=null904(ct,1008400000+100*A+4*i+k,PAIRS);assert nul is not None,cert;certs.append(dict(plant=i,null=k,**cert));parents.append((f'n{i}_{k}',nul))
   for tag,cipher in parents:
    for j in indices:jobs.append(dict(name=f'GATE_A{A}_{tag}_m{j:04d}',tag=tag,plant=i,index=j,ct=cipher,crib=crib(real[j],A)))
  write(G/f'GATE_A{A}_jobs.json',jobs);write(R/f'GATE_INPUT_SEAL1008_{A}.json',dict(answers=answers,jobs=[dict(name=j['name'],sha256=digest([j['ct'],j['crib']]))for j in jobs]));write(R/f'GATE_NULL_CERTIFICATES1008_{A}.json',certs);rows=[]
  for j in jobs:
   if elapsed()+60>=f['gate_stage_deadline_from_task_start_seconds']or elapsed()+60+300>=12000:break
   s,h=call(j['name'],A,j['ct'],j['crib'],e=e,orth=True,cap=60);rows.append(dict(tag=j['tag'],plant=j['plant'],index=j['index'],**s))
  complete=len(rows)==len(jobs);seal(f'GATE_A{A}',rows);grades=[]
  for i in range(4):
   ans=read(G/'answers'/f'GATE_A{A}_{i}.json');hh=[]
   for s in rows:
    if s['tag']==f'p{i}':hh += [dict(call=s['name'],**json.loads(x))for x in(G/'outputs'/(s['name']+'.jsonl')).read_text().splitlines()if '"q"'in x]
   hh.sort(key=lambda h:(h['w'],h['q']));negative=[s for s in rows if s['plant']==i and(s['tag']!=f'p{i}'or s['index']!=ans['hidden_index'])];correct=sum(a==b for x,y in zip(hh[0]['text'],ans['text'])for a,b in zip(x,y))if hh else 0;residual=[[b,t,a,z]for b,(x,y)in enumerate(zip(ans['text'],hh[0]['text']))for t,(a,z)in enumerate(zip(x,y))if a!=z]if hh else []
   if hh:
    ct=next(j['ct']for j in jobs if j['name']==hh[0]['call']);replay('M61_A4',hh[0]['w'],hh[0]['q'],hh[0]['text'],ct,A);replay('M61_A4',ans['w'],ans['q'],ans['text'],ct,A)
   clean=complete and all(s['status']=='EMPTY'for s in negative);unique=bool(hh)and all(s['exhaustive']for s in rows if s['tag']==f'p{i}')and len({tuple(map(tuple,h['text']))for h in hh})==1;passed=bool(hh)and correct>=1007 and clean and(not unique or correct==1027)
   grades.append(dict(plant=i,correct=correct,exact=correct==1027,passed=passed,selected_call=hh[0]['call']if hh else None,residual=residual,equivalence_certified=bool(hh),unique_text_in_exhaustive_crib_set=unique,negative_keys=sum(s['hits']for s in negative),negative_caps=sum(not s['exhaustive']for s in negative),positive_keys=len(hh)))
  passing=sum(g['passed']for g in grades)>=3 and all(g['negative_keys']==g['negative_caps']==0 for g in grades);item=dict(A=A,e=e,passed=passing,complete=complete,remaining_calls=len(jobs)-len(rows),status='COMPLETE'if complete else'TIME_LIMIT',grades=grades,calls=len(rows),keys=sum(s['hits']for s in rows),caps=sum(not s['exhaustive']for s in rows));out.append(item);write(R/'GATE_RESULT1008.json',dict(arms=out,authorized=[x['A']for x in out if x['passed']]));clock('stage5_gate_alphabet_checkpoint',A=A,e=e,passed=passing,exact=sum(g['exact']for g in grades))
 if any(not x['complete']for x in out):write(R/'REQUEST_DRAFT_1008.json',dict(unsubmitted=True,reason='Frozen gate180minute deadline or200machine-minute task ceiling',arms=[dict(A=x['A'],remaining_gate_calls=x['remaining_calls'])for x in out if not x['complete']]))
 clock('stage5_gate_checkpoint')
if __name__=='__main__':{'freeze':freeze,'gate':gate}[sys.argv[1]]()
