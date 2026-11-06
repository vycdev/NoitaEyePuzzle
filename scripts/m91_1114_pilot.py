"""Sealed natural-prose diagnostics after Stage1 failed qualification.

No result in this file can authorize Eye access: designs must also have a
sound passage premise and the required passage-off identifiability contrast.
"""
from m91_1114_controls import MODELS
from m91_1114_sources import *
def pushed(path):
 data=subprocess.check_output(['git','show','origin/main:'+str(path.relative_to(ROOT))],cwd=ROOT)
 assert hashlib.sha256(data).hexdigest()==sha(path),('NOT_PUSHED',str(path))
def prepare():
 clock('stage2_pilot_prepare_before');assert read(R/'CONTROLS1114.json')['status']=='NUMERICAL_CONTROLS_PASS'
 books=read(R/'PILOT_SOURCES1114.json')['books'];cases=[]
 for mi,m in enumerate(MODELS):
  for i,b in enumerate(books):
   seed=1114200000+100*mi+i;nullseed=1114250000+100*mi+i;q=random.Random(seed).randrange(83);sig=list(range(83));random.Random(seed+3000).shuffle(sig)
   pt,prov,copies=source_join(m,q,seed,(ROOT/b['normalized']['path']).read_text());ct=encode(m,q,pt,sig);ms,hits=measures(ct,copies)
   try:child,cert=strict_null(ct,nullseed)
   except ValueError as e:child=None;cert=json.loads(str(e))
   inp=G/f'inputs/{m}_pilot_plant{i}.json';ans=G/f'answers/{m}_pilot{i}.json';null=G/f'inputs/{m}_pilot_null{i}.json';cp=R/f'NULLCERT_{m}_{i}_1114.json'
   write(inp,dict(ciphertext=ct));write(ans,dict(model=m,seed=seed,book=b['book'],q=q,naming=sig,plaintext=pt,provenance=prov));write(null,dict(ciphertext=child,status=cert.get('status','CERTIFIED')));write(cp,cert)
   cases.append(dict(model=m,i=i,seed=seed,nullseed=nullseed,book=b['book'],plant=pin(inp),answer=pin(ans),null=pin(null),null_certificate=pin(cp),metrics=ms,facts=facts(ms)))
 write(R/'PILOT1114.json',dict(status='FROZEN_DIAGNOSTIC_ONLY_BEFORE_CALLS',models=MODELS,cases=cases,eligible_Stage1_survivors=[],no_Eye_authorization=True,source='1054/1076verbatim-window builder with disclosed artificial joins,18nonzero-offset34character source copies,36natural prefix relationships and two5character source bridges chosen only for the fixed49cell output mask; no planted-key or book redraw.',detector=pin(ROOT/'scripts/m61_core751.cpp'),inverter=pin(ROOT/'scripts/m91_1114_census.cpp'),passage_first_reference=pin(ROOT/'scripts/m91_1114_isoinv.py'),binary=pin(G/'census'),models_source=pin(ROOT/'scripts/m91_1114_models.py'),cap_seconds_per_call=30,key_cap=2**20,primary_mode='centraltrim4on every frozen maximal detector hit, with physical legality propagation; the single prospective repair of full-hit equations. Fullhit mode is retained as the original conditional consumer. Both are checked against true key only after sealing every selected output.',selection='UnchangedSELECTOR1076table; all legal keys scored; complete calls only; exact ties flattened plaintext thenreset thennaming. A27v3reportonly.',success='>=3/4correct>=98%, all residuals certified ciphertext-equivalent and all messages reencryption exact; unique plaintext exact; at least3/4strictnulls empty or unreadable; source/admission facts pass; also sound detector-to-copy premise and passage-off undetermined-key contrast required. Lacking Stage1qualification blocks POWERED regardless of diagnostic wholeciphertext recovery.',owner_gate='No owner gate and no Eye access without complete qualification and a subsequently pushed FREEZE1114. This pilot receipt is not FREEZE1114.'))
 clock('stage2_inputs_sealed',plants=12,nulls=12);checkpoint('stage2 seal frozen natural prose diagnostic plants and strict nulls')
def run():
 clock('stage2_pilot_calls_before');pushed(R/'PILOT1114.json');calls=[]
 for row in read(R/'PILOT1114.json')['cases']:
  for kind in ['plant','null']:
   ct=read(ROOT/row[kind]['path'])['ciphertext']
   for mode in [1,2,0]:
    label=f'{row["model"]}_pilot_{kind}{row["i"]}_mode{mode}'
    if ct is None:
     path=G/f'outputs/{label}.json';write(path,dict(status='NULL_LAW_INFEASIBLE',accepted_keys=None,witnesses=[],selected=None))
     call=dict(model=row['model'],label=label,eqmode=mode,status='NULL_LAW_INFEASIBLE',accepted_keys=None,seconds=0,output=pin(path))
    else:obj,call=solve(row['model'],ct,label,eqmode=mode,cap=30,score=True)
    calls.append(dict(model=row['model'],i=row['i'],kind=kind,mode=mode,call=call))
  clock('stage2_pilot_case_sealed',model=row['model'],case=row['i'])
 write(R/'OUTPUT_SEAL1114.json',dict(calls=calls,all_outputs_and_selections_sealed_before_answers=True,same_executor_procedural_separation='No independent-human or OS-enforced blindness claimed. Inputs-only solver calls, answer files opened only by subsequent grading phase. Stage1engineering controls were unblinded and separately labelled.'))
 checkpoint('stage2 seal all natural prose outputs and selections before grading')
def grade():
 clock('stage2_grade_before');pushed(R/'OUTPUT_SEAL1114.json');calls=read(R/'OUTPUT_SEAL1114.json')['calls'];rows=[]
 for row in read(R/'PILOT1114.json')['cases']:
  ans=read(ROOT/row['answer']['path']);ct=read(ROOT/row['plant']['path'])['ciphertext'];hits=independent_detect(ct);eq=literal_copy_equations(row['model'],ct,hits,ans['naming']);trimmed=[dict(h,s=h['s']+4,u=h['u']+4,n=h['n']-8) for h in hits]
  repaired=literal_copy_equations(row['model'],ct,trimmed,ans['naming']);grades=[]
  for mode in [1,2,0]:
   c=next(c for c in calls if c['model']==row['model'] and c['i']==row['i'] and c['kind']=='plant' and c['mode']==mode)
   no=next(c for c in calls if c['model']==row['model'] and c['i']==row['i'] and c['kind']=='null' and c['mode']==mode)
   obj=read(ROOT/c['call']['output']['path']);null=read(ROOT/no['call']['output']['path']);w=obj['selected'];complete=obj['status']=='COMPLETE'
   accuracy=sum(a==b for a,b in zip(sum(ans['plaintext'],[]),sum(w['text'],[]))) if w else 0
   re=bool(w) and physical_literal(row['model'],w['key'],w['text'],w['naming'])==ct
   truth_re=physical_literal(row['model'],ans['q'],ans['plaintext'],ans['naming'])==ct;assert truth_re
   true_eq=True if mode==0 else all(z['constant'] for z in (eq if mode==1 else repaired))
   # Full naming/reset is directly checked against every defining predicate.
   true_legal=truth_re and true_eq
   v3=features(w['text']) if w else None
   if w:
    independently=independent_features(w['text']);assert all(abs(v3[k]-independently[k])<1e-7 for k in v3)
    assert abs(score_text(w['text'])-obj['best_score'])<1e-7
   nread=bool(null.get('selected')) and features(null['selected']['text'])['accepted_v3']
   null_ok=null['status']=='COMPLETE' and (null['accepted_keys']==0 or not nread)
   cert=bool(w) and re and truth_re
   success=complete and true_legal and accuracy>=1007 and cert and all(row['facts'].values())
   grades.append(dict(mode=mode,status=obj['status'],keys=obj['accepted_keys'],truth_in_set=true_legal,correct=accuracy,total=1027,selected_reencrypts=re,residuals_certified=cert,residual_coordinates=[(b,t) for b,(rr,ss) in enumerate(zip(ans['plaintext'],w['text'])) for t,(a,c) in enumerate(zip(rr,ss)) if a!=c] if cert else [],A27_v3=v3,null_status=null['status'],null_keys=null['accepted_keys'],null_readable=nread,null_ok=null_ok,measured_success=success))
  rows.append(dict(model=row['model'],i=row['i'],book=row['book'],facts=row['facts'],detected=len(hits),full_hit_false=sum(not q['constant'] for q in eq),trim4_false=sum(not q['constant'] for q in repaired),grades=grades))
 summary=[]
 for m in MODELS:
  rr=[r for r in rows if r['model']==m];primary=[next(g for g in r['grades'] if g['mode']==2) for r in rr]
  summary.append(dict(model=m,primary_successes=sum(g['measured_success'] for g in primary),primary_truth_retained=sum(g['truth_in_set'] for g in primary),null_ok=sum(g['null_ok'] for g in primary),verdict='ISOINV_WALL',POWERED=False,reason='No sound detector-to-copy implication; original and repaired equation consumers are tested literally. Wholeciphertext-only recovery is diagnostic and supplies no passage-identification or owner-gate credit.'))
 write(R/'POWER1114.json',dict(models=summary,rows=rows,POWERED=[],Stage1_qualified=[],Eye_reads=0,owner_gate_credit=0,rule='Original task success requires all controls, a sound passage-derived key census and the passage-off contrast. Numerical/synthetic wholeciphertext diagnostics cannot bypass those requirements.'))
 clock('stage2_grade_complete',powered=0);checkpoint('stage2 grade sealed passage inversion pilots without Eye authorization')
if __name__=='__main__':globals()[sys.argv[1]]()
