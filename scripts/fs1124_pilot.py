"""Input and output seals around the fresh four-recipe pilot."""
from fs1124_sources import *
from fs1124_harness import run_child
MODELS=['CUBIC','BITREVERSE','GRAY','CUBIC_JUMP'];RUNGS=['R1','R2','R3','R4'];CAP=60

def make_case(mi,ri,i,book,phase='pilot',pair_index=0):
 m=MODELS[mi];rung=RUNGS[ri];r=4*mi+ri;seed=(1124200000+100*r+i) if phase=='pilot' else 1124400000+100*pair_index+i;ns=(1124250000+100*r+i) if phase=='pilot' else 1124450000+100*pair_index+i;rng=random.Random(seed)
 D=tuple(sorted(rng.sample(range(1,83),27))) if rung=='R4' else rng.choice(books_for(m,rung));q=rng.randrange(83);sig=list(range(83));random.Random(seed+3000).shuffle(sig);tag=f'{phase}_{m}_{rung}_{i}';inp=G/f'inputs/{tag}_plant.json';ans=G/f'answers/{tag}.json';nul=G/f'inputs/{tag}_null.json';certpath=G/f'inputs/{tag}_nullcert.json'
 # R4 plants name source letters by a random legal ordering of the drawn set.
 if rung=='R4':D=list(D);rng.shuffle(D);D=tuple(D)
 try:
  pt,prov=source_join_d(m,q,seed,(ROOT/book['normalized']['path']).read_text(),D);ct=encode_d(m,q,pt,sig,D);write(ans,dict(model=m,rung=rung,seed=seed,D=D,q=q,naming=sig,plaintext=pt,provenance=prov))
  try:child,cert=strict_null(ct,ns)
  except ValueError as e:child=None;cert=json.loads(str(e))
  except RuntimeError as e:child=None;cert=dict(status='NULL_BUILD_ATTEMPT_CAP',seed=ns,error=str(e),no_redraw=True)
  write(inp,dict(ciphertext=ct,status='BUILT'));write(nul,dict(ciphertext=child,status=cert.get('status','CERTIFIED')));structure=structural(ct)
 except RuntimeError as e:
  ct=None;cert=dict(status='SOURCE_BUILDER_ATTEMPT_CAP',seed=seed,error=str(e),no_redraw=True);write(inp,dict(ciphertext=None,status=cert['status']));write(nul,dict(ciphertext=None,status=cert['status']));write(ans,dict(status=cert['status']));structure=None
 write(certpath,cert)
 return dict(model=m,rung=rung,mi=mi,ri=ri,r=r,i=i,seed=seed,nullseed=ns,book=book['book'],phase=phase,plant=pin(inp),answer=pin(ans),null=pin(nul),null_certificate=pin(certpath),structure=structure)

def prepare():
 clock('stage2_before');assert read(R/'CONTROLS1124.json')['status']=='PASS'
 # Repair the administrative domain to include the current step before source content.
 from fs1124_stage0 import audit
 inv=audit();res=read(R/'RESERVATIONS1124.json');res['audit_after_current_reservation']={k:v for k,v in inv.items() if k not in ['ids','hashes']};own=set(res['reserved_ids']);old=read(G/'freshness_inventory.json');old['ids']=sorted(set(old['ids'])-own);write(G/'freshness_inventory.json',old);res['self_reservation_rule']='Own current1124 reserved IDs removed from prior-book denyset; all earlier and foreign IDs remain excluded.';write(R/'RESERVATIONS1124.json',res)
 build_support();language();books=fresh_sources('pilot')
 protocol=dict(status='FROZEN_BEFORE_PLANTS',models=MODELS,rungs=RUNGS,recipe_reason='CUBIC/CUBIC_JUMP compare regular and irregular step priors; BITREVERSE/GRAY include cycle-walk charts and the two powered1121ADD-at16 pairs. No Eye facts selected these four.',cap_seconds=CAP,watchdog_seconds=CAP+10,solver='Symbolic CP-SAT repeated explicit(X,q,D)nogoods until UNSAT; no hybrid in pilot. Only complete sets may be selected. Independent forward Z3 or literal solver confirms every empty completed set before EXCLUDES.',EXCLUDES='Both strict nulls complete and empty, independently UNSAT. Infeasible/capped builder or solver is failure.',POWERED='EXCLUDES plus both plants complete, retain true physical key up to source-name quotient, >=98% selected characters, legal exact re-encryption of planted and selected texts certifying every residual.',selector='SELECTOR1076 order5 table; R4 source substitution4x1600moves with deterministic frequency start plus3random starts; seed1124600000+key index. Score ties plaintext,q,sigma,D. A27v3 report only.',r_formula='r=4*recipe_index+rung_index; plant1124200000+100*r+case; null1124250000+100*r+case.',source_rule='Pinned1054/1076 builder, first49mask; fixed10000attempt source bridges and strictnull builder. No redraw from outcomes.',separation='Procedural generation with input-only child requests; pushed input and output seals, answers graded only after output push. Same executor, no OS-enforced answer isolation.',pins=[pin(p) for p in (ROOT/'scripts').glob('fs1124_*.py')],Eye_reads=0)
 write(R/'PILOT_PROTOCOL1124.json',protocol);checkpoint('stage2 freeze pilot settings fresh source books and 60second caps')
 cases=[make_case(mi,ri,i,book) for mi in range(4) for ri in range(4) for i,book in enumerate(books)]
 write(R/'PILOT_INPUTS1124.json',dict(status='SEALED_BEFORE_CALLS',cases=cases,protocol=pin(R/'PILOT_PROTOCOL1124.json')));clock('stage2_inputs_sealed',cases=len(cases));checkpoint('stage2 seal all32plant and32strictnull pilot inputs')

def run():
 clock('stage2_calls_before');pushed(R/'PILOT_INPUTS1124.json');cases=read(R/'PILOT_INPUTS1124.json')['cases'];calls=[]
 for row in cases:
  for kind in ['plant','null']:
   clock('stage2_call_before',model=row['model'],rung=row['rung'],case=row['i'],kind=kind);inp=read(ROOT/row[kind]['path']);label=f'pilot_{row["model"]}_{row["rung"]}_{row["i"]}_{kind}'
   if inp['ciphertext'] is None:
    obj=dict(status=inp['status'],accepted_keys=0,selected=None,seconds=0,reason='Frozen source/null builder failed; no redraw');write(G/f'outputs/{label}.result.json',obj)
   else:obj=run_child('cp',label,CAP,model=row['model'],rung=row['rung'],ct=inp['ciphertext'],method='nogood',select=True)
   calls.append(dict(model=row['model'],rung=row['rung'],i=row['i'],kind=kind,result=pin(G/f'outputs/{label}.result.json')));write(G/'outputs/PILOT_CALLS_PARTIAL1124.json',calls)
 write(R/'PILOT_OUTPUT_SEAL1124.json',dict(status='ALL_OUTPUTS_SEALED_BEFORE_GRADING',calls=calls));clock('stage2_outputs_sealed',calls=len(calls));checkpoint('stage2 seal64pilot outputs before answer grading')

def grade():
 clock('stage2_grade_before');pushed(R/'PILOT_OUTPUT_SEAL1124.json');cases=read(R/'PILOT_INPUTS1124.json')['cases'];calls=read(R/'PILOT_OUTPUT_SEAL1124.json')['calls'];rows=[]
 for row in cases:
  pair={c['kind']:read(ROOT/c['result']['path']) for c in calls if (c['model'],c['rung'],c['i'])==(row['model'],row['rung'],row['i'])};o=pair['plant'];nu=pair['null'];ans=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];w=o.get('selected');retained=False;correct=0;exact=False;res=[]
  if ct is not None and o.get('all_keys'):
   trueD=ans['D'];order=sorted(range(27),key=lambda a:trueD[a]);rename={a:j for j,a in enumerate(order)}
   for z in (json.loads(line) for line in (ROOT/o['all_keys']['path']).read_text().splitlines()):
    if z['key']==ans['q'] and z['naming']==ans['naming'] and (z['D']==trueD if row['rung']!='R4' else z['D']==sorted(trueD)):
     retained=z['text']==(ans['plaintext'] if row['rung']!='R4' else [[rename[a] for a in body] for body in ans['plaintext']]);break
  if w:
   correct=sum(a==b for a,b in zip(sum(w['text'],[]),sum(ans['plaintext'],[])));exact=physical_literal_d(row['model'],w['key'],w['text'],w['naming'],w['D'])==ct and physical_literal_d(row['model'],ans['q'],ans['plaintext'],ans['naming'],ans['D'])==ct
   res=[[b,t] for b,(body,true) in enumerate(zip(w['text'],ans['plaintext'])) for t,(a,c) in enumerate(zip(body,true)) if a!=c]
  independent=None
  if nu['status']=='COMPLETE' and nu['accepted_keys']==0:
   ni=read(ROOT/row['null']['path'])['ciphertext'];independent=run_child('z3',f'pilot_{row["model"]}_{row["rung"]}_{row["i"]}_null_independent',60,model=row['model'],rung=row['rung'],ct=ni)
  excludes=nu['status']=='COMPLETE' and nu['accepted_keys']==0 and independent is not None and independent['status']=='UNSAT';success=o['status']=='COMPLETE' and retained and correct>=math.ceil(.98*sum(L)) and exact
  rows.append(dict(model=row['model'],rung=row['rung'],i=row['i'],plant_status=o['status'],plant_keys=o.get('accepted_keys',0),plant_seconds=o.get('outer_seconds',o['seconds']),build_seconds=o.get('build_seconds'),null_status=nu['status'],null_keys=nu.get('accepted_keys',0),null_seconds=nu.get('outer_seconds',nu['seconds']),null_build_seconds=nu.get('build_seconds'),independent_status=independent['status'] if independent else None,true_key_retained=retained,correct=correct,total=sum(L),selected_reencrypts=exact,residuals_certified=exact,residual_coordinates=res,plant_success=success,null_excludes=excludes,A27_v3=features(w['text']) if w else None))
 pairs=[]
 for m in MODELS:
  for rung in RUNGS:
   rr=[r for r in rows if (r['model'],r['rung'])==(m,rung)];pairs.append(dict(model=m,rung=rung,EXCLUDES=all(r['null_excludes'] for r in rr),POWERED=all(r['plant_success'] and r['null_excludes'] for r in rr),plant_keys=[r['plant_keys'] for r in rr],null_keys=[r['null_keys'] for r in rr],plant_status=[r['plant_status'] for r in rr],null_status=[r['null_status'] for r in rr],plant_seconds=[r['plant_seconds'] for r in rr],null_seconds=[r['null_seconds'] for r in rr]))
 result=dict(status='COMPLETE',pairs=pairs,rows=rows,EXCLUDES=sum(r['EXCLUDES'] for r in pairs),POWERED=sum(r['POWERED'] for r in pairs),verdict='ADVANCE' if any(r['EXCLUDES'] for r in pairs) else 'FREESTEP_WALL',owner_gate_credit=0,Eye_reads=0);write(R/'PILOT_VERDICTS1124.json',result);clock('stage2_complete',EXCLUDES=result['EXCLUDES'],POWERED=result['POWERED']);checkpoint('stage2 pilot verdicts and exact completion anatomy')
if __name__=='__main__':globals()[sys.argv[1]]()
