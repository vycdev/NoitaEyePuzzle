"""Fresh member-hidden puzzle recovery gate, only for unary-open families."""
from ph1102_science import *
from ph1102_selector import sweep
from ph1102_independent import physical

def freeze():
 clock('stage3_freeze_before');p=R/'EYE_UNARY1102.json';pushed(p);u=read(p);assert u['verdict']=='EYE_UNARY_OPEN';members=read(ROOT/u['open_members']['path']);families=[f for f in FAMILIES if any(e['member']['family']==f for e in members)]
 write(R/'GATE_FREEZE1102.json',dict(before_new_books_or_plants=True,gate_families=families,members=u['open_members'],member_counts=u['open_member_counts'],draw='Independent uniform random.choice from each frozen open subset, with replacement; member hidden in separate evaluator answers.',draw_seed=1102060000,source_seed=1102070000,naming_seed_offset=3000,null_seed_offset=1000,source='Unchanged1094 joined public natural prose; newly reserved disjoint books, four per family, no key/source redraw if a structural fact fails.',source_slots={f:i for i,f in enumerate(families)},source_candidate_block=80,cap_seconds_per_member=30,cap_seconds_per_packet=240,class_cap=65536,selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),success='At least3of4>=1007/1027, exact9bodyreencryption under selected legal member and naming; all residual differences thereby ciphertext-equivalent to verified planted text. Unique union plaintext exact. All4strictnulls must COMPLETEEMPTY. Every call complete; capsUNRESOLVED never pass.',equivalence='Both alternative plaintext/key pairs must reencrypt the same complete packet under legal members of the same frozen family.',seals='Pushed inputs before solving, all outputs and selections pushed before independent grading opens answers. Procedural same-executor separation, no OS isolation claim.',Eye='After each family fresh gate passes, seal EYE_FREEZE1102 before its sole open-member sweep on Eye plus the same four strict Eye-parent nulls from stage2. Same240seconds/packet and30seconds/member; A27v3reportonly.',execution_pins=[pin(ROOT/'scripts'/p) for p in ['ph1102_models.py','ph1102_gate.py','ph1102_selector.py','ph1102_science.py','m87_1091_census.py','bs1094_select.py']]))
 checkpoint('stage3 freeze member-hidden gates on the unary-open subsets before fresh sources')

def sources(fam):
 f=read(R/'GATE_FREEZE1102.json');slot=f['source_slots'][fam];res=read(R/'RESERVATIONS1102.json');inv=read(G/'freshness_1102_inventory.json');old=set(inv['hashes']);selected=[];rejected=[]
 for bid in res['reserved_ids'][slot*80:slot*80+80]:
  assert bid not in inv['ids'] and bid not in res['selector_training_ids']
  try:
   b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'prior public prose hash collision';selected.append(b)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)))
  clock('stage3_source_candidate',family=fam,book=bid,selected=len(selected))
 assert len(selected)==4,'External source candidate pool unavailable/exhausted; no plants generated'
 write(R/f'{fam}_SOURCE1102.json',dict(books=selected,used_ids=[b['book'] for b in selected],rejected=rejected,before_plants=True));res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in selected});write(R/'RESERVATIONS1102.json',res);checkpoint(f'stage3 reserve four fresh public prose books for {fam}');return selected

def prepare(fam):
 clock('stage3_prepare_before',family=fam);p=R/'GATE_FREEZE1102.json';pushed(p);f=read(p);fi=f['gate_families'].index(fam);books=sources(fam);members=[e for e in read(ROOT/f['members']['path']) if e['member']['family']==fam];draw=random.Random(f['draw_seed']+fi);cases=[]
 for k,b in enumerate(books):
  m=draw.choice(members)['member'];seed=f['source_seed']+10000*fi+k;pt,prov,copies=source_join(seed,(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(seed+3000).shuffle(sig);ct=encode(m,pt,sig);child,cert=make_null(m,ct,seed+1000,pt);ms,_=measures(ct,copies);checks=invariant_facts(ct,0);transport=transport_facts(ms)
  ip=G/f'inputs/{fam}_plant{k}.json';ap=G/f'answers/{fam}_{k}.json';np_=G/f'inputs/{fam}_null{k}.json';cp=R/f'{fam}_NULLCERT{k}_1102.json';write(ip,dict(ciphertext=ct));write(ap,dict(plaintext=pt,naming=sig,member=m,provenance=prov,book=b['book']));write(np_,dict(ciphertext=child));write(cp,cert)
  cases.append(dict(i=k,seed=seed,book=b['book'],plant=pin(ip),answer=pin(ap),null=pin(np_),certificate=pin(cp),facts=checks,transport=transport,facts_pass=checks['pass'] and all(transport.values()),natural_F=bool(motif(ct)),F_witnesses=len(motif(ct))))
 write(R/f'{fam}_INPUT_SEAL1102.json',dict(cases=cases,before_solving=True,member_hidden=True,source=pin(R/f'{fam}_SOURCE1102.json')));clock('stage3_inputs_complete',family=fam);checkpoint(f'stage3 seal four fresh member-hidden {fam} plants and strict nulls')

def run(fam):
 clock('stage3_run_before',family=fam);p=R/f'{fam}_INPUT_SEAL1102.json';pushed(p);f=read(R/'GATE_FREEZE1102.json');members=[e for e in read(ROOT/f['members']['path']) if e['member']['family']==fam];outs=[]
 for c in read(p)['cases']:
  for kind in ['plant','null']:
   clock('stage3_packet_before',family=fam,case=c['i'],kind=kind);ct=read(ROOT/c[kind]['path'])['ciphertext'];sw=sweep(ct,members,f'{fam}_gate_{kind}{c["i"]}',budget=f['cap_seconds_per_packet']);outs.append(dict(i=c['i'],kind=kind,sweep=sw));clock('stage3_packet_complete',family=fam,case=c['i'],kind=kind,classes=sw['legal_classes'],unresolved=sw['unresolved'])
 write(R/f'{fam}_OUTPUT_SEAL1102.json',dict(calls=outs,before_answers=True));checkpoint(f'stage3 seal all {fam} gate outputs and selections before grading')

def grade(fam):
 clock('stage3_grade_before',family=fam);p=R/f'{fam}_OUTPUT_SEAL1102.json';pushed(p);outs=read(p)['calls'];rows=[]
 for c in read(R/f'{fam}_INPUT_SEAL1102.json')['cases']:
  a=read(ROOT/c['answer']['path']);ct=read(ROOT/c['plant']['path'])['ciphertext'];replay_witness(a['member'],ct,dict(text=a['plaintext'],naming=a['naming']),physical(a['member'],ct));sw=next(x['sweep'] for x in outs if x['i']==c['i'] and x['kind']=='plant');nw=next(x['sweep'] for x in outs if x['i']==c['i'] and x['kind']=='null');o=read(ROOT/sw['union']['path']);sel=sw['selection'];w=read(ROOT/sel['selected']['path'])['selected'] if sel['status']=='SELECTED' else None
  correct=sum(x==y for r,s in zip(a['plaintext'],w['text']) for x,y in zip(r,s)) if w else 0;present=any(z['text']==a['plaintext'] for z in o['witnesses']);cert=bool(w and present and sw['unresolved']==0)
  if w:replay_witness(w['member'],ct,w,physical(w['member'],ct))
  silent=nw['unresolved']==0 and nw['legal_classes']==0;success=cert and correct>=1007 and (o['classes']!=1 or correct==1027) and c['facts_pass'];residuals=[dict(body=b,offset=t,planted=x,recovered=y) for b,(r,s) in enumerate(zip(a['plaintext'],w['text'])) for t,(x,y) in enumerate(zip(r,s)) if x!=y] if w else None
  rows.append(dict(case=c['i'],correct=correct,total=1027,success=success,exact9body_reencryption=bool(w),residuals_certified=cert,residuals=residuals,classes=o['classes'],unresolved=sw['unresolved'],null_silent=silent,null_classes=nw['legal_classes'],null_unresolved=nw['unresolved'],natural_F=c['natural_F'],source_facts_pass=c['facts_pass']))
 passed=sum(r['success'] for r in rows)>=3 and all(r['null_silent'] for r in rows);write(R/f'{fam}_GRADE1102.json',dict(rows=rows,successes=sum(r['success'] for r in rows),passed=passed,verdict='PASS' if passed else 'GATE_FAIL'));clock('stage3_family_complete',family=fam,passed=passed);checkpoint(f'stage3 {fam} fresh owner gate '+('PASS' if passed else 'FAIL'))
if __name__=='__main__':
 if sys.argv[1]=='freeze':freeze()
 else:globals()[sys.argv[1]](sys.argv[2])
