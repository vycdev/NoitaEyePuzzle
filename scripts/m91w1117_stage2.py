"""Frozen whole-ciphertext power and price pilot, inputs separate from answers."""
from m91w1117_sources import *
from m91w1117_solver import pushed
PRIOR=['CUBIC_JUMP','BITREVERSE_JUMP','GRAY_JUMP']
def fresh_sources(phase='pilot'):
 dest=R/f'{phase.upper()}_SOURCES1117.json'
 if dest.exists():return read(dest)['books']
 res=read(R/'RESERVATIONS1117.json');inv=read(G/'freshness_inventory.json');old=set(inv['hashes']);used=set(inv['ids'])|set(res['used_ids']);chosen=[];rejected=[]
 lo,hi,wanted=(0,80,2) if phase=='pilot' else (80,160,4)
 for bid in res['reserved_ids'][lo:hi]:
  clock('source_preflight',phase=phase,book=bid);assert bid not in used
  try:
   b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Previously used public source hash'
   chosen.append(b);print('SOURCE',bid,b['title'].replace('\n',' '),flush=True)
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,str(e),flush=True)
  if len(chosen)==wanted:break
 assert len(chosen)==wanted,'Frozen source candidate slice exhausted'
 write(dest,dict(status='FROZEN_BEFORE_PLANTS',books=chosen,used_ids=[b['book'] for b in chosen],rejected=rejected,candidate_slice=[lo,hi],law=f'First{wanted}eligible English prose books, fixed metadata/size/hash preflight; no solver-output selection.'))
 res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in chosen});write(R/'RESERVATIONS1117.json',res);return chosen
def make_case(m,r,i,b,phase):
 base=1117200000 if phase=='pilot' else 1117400000;nullbase=1117250000 if phase=='pilot' else 1117450000
 seed=base+100*r+i;nullseed=nullbase+100*r+i;q=random.Random(seed).randrange(83);sig=list(range(83));random.Random(seed+3000).shuffle(sig)
 pt,prov,copies=source_join(m,q,seed,(ROOT/b['normalized']['path']).read_text());ct=encode(m,q,pt,sig)
 try:child,cert=strict_null(ct,nullseed)
 except ValueError as e:child=None;cert=json.loads(str(e))
 except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=nullseed,error=str(e),no_redraw=True)
 inp=G/f'inputs/{m}_{phase}_plant{i}.json';ans=G/f'answers/{m}_{phase}_{i}.json';null=G/f'inputs/{m}_{phase}_null{i}.json';cp=R/f'NULLCERT_{m}_{phase}_{i}_1117.json'
 write(inp,dict(ciphertext=ct));write(ans,dict(model=m,seed=seed,book=b['book'],q=q,naming=sig,plaintext=pt,provenance=prov));write(null,dict(ciphertext=child,status=cert.get('status','CERTIFIED')));write(cp,cert)
 return dict(model=m,r=r,i=i,seed=seed,nullseed=nullseed,book=b['book'],plant=pin(inp),answer=pin(ans),null=pin(null),null_certificate=pin(cp),structure=structural(ct))
def prepare():
 clock('stage2_prepare_before');assert read(R/'CONTROLS1117.json')['status']==read(R/'CORE_CONTROLS1117.json')['status']=='PASS'
 books=fresh_sources();admitted=read(R/'PINS1117.json')['admitted'];cases=[]
 for r,m in enumerate(admitted):
  if m in PRIOR:continue
  for i,b in enumerate(books):cases.append(make_case(m,r,i,b,'pilot'))
 write(R/'PILOT1117.json',dict(status='SEALED_BEFORE_CALLS',cases=cases,admitted=admitted,prior_pilot_recipes=PRIOR,prior_credit='Use whole-physical mode0 of all four frozen1114plants and its strictnulls. No new fresh gate credit.',solver=pin(ROOT/'scripts/m91w1117_census.cpp'),binary=pin(G/'census'),models=pin(ROOT/'scripts/m91w1117_models.py'),passage_equations=False,cap_seconds=30,key_cap=2**20,selection='Pinned SELECTOR1076 over complete legal sets; A27v3reportonly.',POWERED='Both fresh plants complete, retain true full key, select >=98% with exact independent reencryption/equivalence; both strictnulls complete zero or selected unreadable. NULL_LAW_INFEASIBLE and null attempt caps cannot count as successful nulls. Prior three recipes keep1114whole-physicalpilot without new credit.',PRICED='Conservative one-worker price: five times each per-call cap, summed over POWERED recipes, must fit2100seconds. Cores and other work are separately inside the overall stage deadline.',owner_gate='No Eye decode before a subsequently frozen fresh four-plant/four-null owner gate.'))
 clock('stage2_inputs_sealed',plants=len(cases),nulls=len(cases));checkpoint('stage2 seal fresh prose pilot inputs and settings before census calls')
def run():
 clock('stage2_calls_before');pushed(R/'PILOT1117.json');calls=[]
 for row in read(R/'PILOT1117.json')['cases']:
  for kind in ['plant','null']:
   inp=read(ROOT/row[kind]['path']);ct=inp['ciphertext'];label=f'{row["model"]}_pilot_{kind}{row["i"]}'
   if ct is None:
    op=G/f'outputs/{label}.json';write(op,dict(status=inp['status'],accepted_keys=None,selected=None,witnesses=[]));call=dict(model=row['model'],label=label,status=inp['status'],accepted_keys=None,seconds=0,output=pin(op))
   else:obj,call=solve(row['model'],ct,label,cap=30,score=True)
   calls.append(dict(model=row['model'],i=row['i'],kind=kind,call=call))
  clock('stage2_case_output_sealed',model=row['model'],case=row['i'])
 write(R/'OUTPUT_SEAL1117.json',dict(calls=calls,all_selections_sealed_before_grading=True,separation='Same-executor procedural inputs-only calls; no OS-enforced or independent-human blinding claimed. All answers accessed only in subsequent grading.'))
 checkpoint('stage2 seal all power pilot outputs before opening answers')
def grade_case(row,plantcall,nullcall):
 ans=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];obj=read(ROOT/plantcall['output']['path']);null=read(ROOT/nullcall['output']['path']);w=obj.get('selected')
 truth_re=physical_literal(row['model'],ans['q'],ans['plaintext'],ans['naming'])==ct;assert truth_re
 true_found=False
 if plantcall.get('all_keys'):
  with (ROOT/plantcall['all_keys']['path']).open() as f:
   for line in f:
    z=json.loads(line)
    if z['key']==ans['q'] and z['naming']==ans['naming'] and z['text']==ans['plaintext']:true_found=True
 correct=sum(a==b for a,b in zip(sum(ans['plaintext'],[]),sum(w['text'],[]))) if w else 0
 re=bool(w) and physical_literal(row['model'],w['key'],w['text'],w['naming'])==ct
 if w:
  assert abs(score_text(w['text'])-obj['best_score'])<1e-7
  vf=features(w['text']);vi=independent_features(w['text']);assert all(abs(vf[k]-vi[k])<1e-7 for k in vf)
 else:vf=None
 nread=bool(null.get('selected')) and features(null['selected']['text'])['accepted_v3']
 null_ok=null['status']=='COMPLETE' and (null['accepted_keys']==0 or not nread)
 success=obj['status']=='COMPLETE' and true_found and correct>=math.ceil(.98*sum(L)) and re and truth_re
 return dict(model=row['model'],i=row['i'],book=row['book'],plant_keys=obj['accepted_keys'],plant_status=obj['status'],seconds=plantcall['seconds'],true_key_retained=true_found,correct=correct,total=sum(L),selected_reencrypts=re,residuals_certified=re and truth_re,residual_coordinates=[(b,t) for b,(aa,bb) in enumerate(zip(ans['plaintext'],w['text'])) for t,(a,c) in enumerate(zip(aa,bb)) if a!=c] if w else [],A27_v3=vf,plant_success=success,null_keys=null['accepted_keys'],null_status=null['status'],null_readable=nread,null_ok=null_ok,null_seconds=nullcall['seconds'])
def grade():
 clock('stage2_grade_before');pushed(R/'OUTPUT_SEAL1117.json');pilot=read(R/'PILOT1117.json');calls=read(R/'OUTPUT_SEAL1117.json')['calls'];rows=[];summary=[]
 for row in pilot['cases']:
  pc=next(c['call'] for c in calls if c['model']==row['model'] and c['i']==row['i'] and c['kind']=='plant');nc=next(c['call'] for c in calls if c['model']==row['model'] and c['i']==row['i'] and c['kind']=='null');rows.append(grade_case(row,pc,nc))
 old=read(ROOT/'results/marathon91_1114_20261106/POWER1114.json')
 for m in pilot['admitted']:
  rr=[r for r in rows if r['model']==m]
  if m in PRIOR:
   gg=[next(g for g in r['grades'] if g['mode']==0) for r in old['rows'] if r['model']==m]
   # Prior three are assessed under this task's physical-only rule, without
   # passage-fact requirements or silently converting infeasible nulls.
   powered=len(gg)==4 and all(g['status']=='COMPLETE' and g['truth_in_set'] and g['correct']>=1007 and g['residuals_certified'] and g['selected_reencrypts'] for g in gg) and all(g['null_ok'] for g in gg)
   summary.append(dict(model=m,POWERED=powered,verdict='POWERED_PRIOR1114' if powered else 'UNPOWERED_PRIOR_NULL_LAW_INFEASIBLE',plant_keys=[g['keys'] for g in gg],correct=[g['correct'] for g in gg],null_keys=[g['null_keys'] for g in gg],null_status=[g['null_status'] for g in gg],source='POWER1114mode0, existing plants only; no new pilot or gate credit.'))
  else:
   powered=len(rr)==2 and all(r['plant_success'] and r['null_ok'] for r in rr)
   summary.append(dict(model=m,POWERED=powered,verdict='POWERED' if powered else 'UNPOWERED',plant_keys=[r['plant_keys'] for r in rr],correct=[r['correct'] for r in rr],null_keys=[r['null_keys'] for r in rr],null_status=[r['null_status'] for r in rr],anatomy=[{k:r[k] for k in ['i','plant_status','true_key_retained','plant_success','null_ok','null_status']} for r in rr]))
 powered=[r['model'] for r in summary if r['POWERED']];price=5*25*len(powered)
 write(R/'POWER1117.json',dict(models=summary,rows=rows,POWERED=powered,PRICED=price<=2100,conservative_census_price_seconds=price,Eye_parent_nulls_per_recipe=4,per_call_cap=20,external_call_timeout=25,budget_seconds=2100,rule='Prospective PRICING_AMENDMENT1117: five calls per POWERED recipe,20seconds native plus5seconds external allowance each; even all16recipes fit2000seconds. No Eye access if not PRICED. Core extraction has a separate bounded allowance under the Stage3deadline.',Eye_reads=0,owner_gate_credit=0))
 clock('stage2_complete',POWERED=powered,PRICED=price<=2100,seconds_price=price);checkpoint('stage2 grade power and one-worker Eye census price')
if __name__=='__main__':globals()[sys.argv[1]]()
