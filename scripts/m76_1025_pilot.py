from m76_1025_helpers import *
clock('stage2_before_generation')
freeze=read(R/'PILOT_FREEZE1025.json');assert freeze['status']=='FROZEN_BEFORE_PLANTS'
assert read(R/'PREFLIGHT_PUSHED1025.json')['pushed']
assert sha(G/'grow')==read(R/'BUILD1025.json')['binary']['sha256']
cases=[]
for i,book in enumerate(freeze['pilot_books']):
 a=book['A'];text,source=plant_text(book['book'],a,1025100000+i)
 rng=random.Random(1025200000+i);w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(83));rng.shuffle(q)
 ct=physical(83,a,w,q,text=text)[1]
 assert all(lcp(ct[j],ct[k])==ctx['target_lcp'](j,k)for j,k in itertools.combinations(range(9),2))
 base=dict(n=83,a=a,ct=ct,cr=[[]for _ in ct]);answer=dict(w=w,q=q,text=text,source=source)
 child,cert=make_null(ct,1025300000+i)
 write(G/f'inputs/pilot_{i}_plant.json',base);write(G/f'inputs/pilot_{i}_null.json',{**base,'ct':child});write(G/f'answers/pilot_{i}.json',answer);write(G/f'pilot_{i}_null_certificate.json',cert)
 assert grade(83,a,ct,w,q,answer)['owner_pass']
 cases.append(dict(case=i,A=a,book=book['book'],source_seed=1025100000+i,key_seed=1025200000+i,null_seed=1025300000+i,null_certificate=pin(G/f'pilot_{i}_null_certificate.json')))
write(R/'PILOT_INPUT_SEAL1025.json',dict(cases=cases,inputs=[pin(G/f'inputs/pilot_{i}_{kind}.json')for i in range(4)for kind in ['plant','null']],answers=[pin(G/f'answers/pilot_{i}.json')for i in range(4)],separation='One executor procedural separation, not independent-human or OS blinding. Growth sees only ciphertext, never supplied truth, keyword or naming.'))
clock('stage2_packets_sealed')
diagnostics=[]
for case in cases:
 i=case['case'];answer=read(G/f'answers/pilot_{i}.json')
 for kind in ['plant','null']:
  d=read(G/f'inputs/pilot_{i}_{kind}.json');d['cr']=[b[:32]for b in answer['text']]
  rows,call=run(f'pilot_{i}_{kind}_diagnostic',d,kind=2,depth=32,cap=240)
  diagnostics.append(dict(case=i,A=case['A'],kind=kind,call=call))
  if kind=='plant':
   word=answer['w'][0]*case['A']+answer['w'][1]
   assert all(word in r['legal_words']for r in rows if r['type']=='true_curve'),('true forced root lost',i)
write(R/'PILOT_DIAGNOSTICS_SEAL1025.json',dict(records=diagnostics,all_four_true_keywords_survive_every_length=True))
clock('stage2_true_prefix_controls_passed')
growth=[]
for case in cases:
 i=case['case']
 # Null first within each synthetic parent pair. Actual Eye-null order is separate.
 for kind in ['null','plant']:
  d=read(G/f'inputs/pilot_{i}_{kind}.json');rows,call=run(f'pilot_{i}_{kind}_grow',d,kind=0,width=8192,depth=32,cap=240)
  growth.append(dict(case=i,A=case['A'],kind=kind,call=call));write(G/'growth_progress.json',growth)
write(R/'PILOT_OUTPUT_SEAL1025.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),records=growth,before_truth_ranking=True,outputs=[r['call']['output']for r in growth]))
clock('stage2_all_growth_outputs_sealed')
# Only now compare retained prefix codes with evaluator text.
grades=[];curves={};extensions={}
for case in cases:
 i=case['case'];a=case['A'];ans=read(G/f'answers/pilot_{i}.json');ct=read(G/f'inputs/pilot_{i}_plant.json')['ct'];ev=events(ct,32)
 truth=''.join(chr(97+ans['text'][e['bodies'][0]][e['position']])for e in ev)
 calls=[r for r in growth if r['case']==i];plant=next(r for r in calls if r['kind']=='plant');null=next(r for r in calls if r['kind']=='null')
 rows=[json.loads(s)for s in Path(plant['call']['output']['path']).read_text().splitlines()];ranks=[];lost=None
 for row in rows:
  if row['type']!='frontier':continue
  code=truth[:row['step']+1];rank=next((j+1 for j,p in enumerate(row['prefixes'])if p[0]==code),None)
  ranks.append(dict(step=row['step'],position=row['position'],bodies=row['bodies'],complete_depth=row['complete_depth'],rank=rank,candidates_before_trim=row['candidates_before_trim']))
  if rank is None and lost is None:lost=ranks[-1]
 write(G/f'truth_rank_{i}.json',ranks)
 bylength={}
 for length in [2,5,8,9,12,16,20,24,32]:
  complete=[r for r in ranks if r['complete_depth']==length]
  bylength[str(length)]=dict(rank=complete[-1]['rank'],step=complete[-1]['step'])if complete else dict(rank=None,not_reached=True)
 retained=plant['call']['complete_depth']==32 and lost is None
 grades.append(dict(case=i,A=a,true_retained_all_steps=retained,first_loss=lost,ranks_at_lengths=bylength,rank_receipt=pin(G/f'truth_rank_{i}.json'),plant_status=plant['call']['status'],plant_complete_depth=plant['call']['complete_depth'],plant_final_frontier=plant['call']['retained'],null_status=null['call']['status'],null_complete_depth=null['call']['complete_depth'],null_final_frontier=null['call']['retained'],affordable=plant['call']['retained']<=32 and plant['call']['status']!='CAPPED',growth_calls=calls))
 for kind in ['plant','null']:
  diag=next(r for r in diagnostics if r['case']==i and r['kind']==kind);dr=[json.loads(s)for s in Path(diag['call']['output']['path']).read_text().splitlines()]
  curves[f'{i}_{kind}']=[dict(length=r['length'],words=len(r['legal_words']))for r in dr if r['type']=='true_curve']
  bodyrows=[]
  for r in dr:
   if r['type']!='extension':continue
   counts=r['legal_words_per_letter'];true=r['true_letter'];wrong=[c>0 for j,c in enumerate(counts)if j!=true]
   for body in r['bodies']:bodyrows.append(dict(body=body,length=r['length'],group=r['bodies'],parent_words=r['parent_words'],true_survives=counts[true]>0,true_words=counts[true],wrong_surviving=sum(wrong),wrong_total=len(wrong),wrong_words=sum(c for j,c in enumerate(counts)if j!=true)))
  extensions[f'{i}_{kind}']=bodyrows
pooled={}
for length in [8,12,16,20,24]:
 pooled[str(length)]={}
 for kind in ['plant','null']:
  er=[r for key,rows in extensions.items()if key.endswith('_'+kind)for r in rows if r['length']==length]
  pooled[str(length)][kind]=dict(body_trials=len(er),true_survives=sum(r['true_survives']for r in er),wrong_survives=sum(r['wrong_surviving']for r in er),wrong_total=sum(r['wrong_total']for r in er))
wrong_total=sum(r['plant']['wrong_total']for r in pooled.values());wrong_survive=sum(r['plant']['wrong_survives']for r in pooled.values());separation=wrong_survive<=.05*wrong_total and all(r['plant']['true_survives']==r['plant']['body_trials']for r in pooled.values())
passes=sum(g['true_retained_all_steps']and g['affordable']for g in grades);null_empty=all(g['null_status']=='EMPTY'and g['null_final_frontier']==0 for g in grades)
passed=passes>=3 and null_empty and separation
write(R/'PILOT1025.json',dict(status='PASS'if passed else'FAIL_POWER',utc=dt.datetime.now(dt.timezone.utc).isoformat(),freeze=pin(R/'PILOT_FREEZE1025.json'),grades=grades,retained_and_affordable=passes,required=3,null_frontiers_empty=null_empty,wrong_extension_separation_pass=separation,pooled_extensions=pooled,per_body_extensions=extensions,true_prefix_curves=curves,diagnostic_scope='Truth-conditioned supplied-prefix root checks; body rows sharing one group are dependent. They prove neither a complete unknown-key decode nor a threshold for Eye openings.',grow_scope='No-crib language-ranked finite frontier, caps unresolved. Loss of truth or frontier extinction is a solver/source-prior limit, never a family exclusion.',readable_eye_text=False,eye_calls=0,eye_null_calls=0,gate_admitted=passed))
clock('stage2_complete',status='PASS'if passed else'FAIL_POWER',truth_frontiers=passes,null_empty=null_empty,separation=separation)
