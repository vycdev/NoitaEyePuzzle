"""Release completed reservations; repair completion rule on a fresh cohort."""
from dnam961_t2 import *

def gate(c,cap,correct_owner_rule=False):
 workers=clock('stage5_more_'+c['cell']);start=time.monotonic();base=961590000 if correct_owner_rule else c['seedbase']+1000;cases=[dict(kind='PLANT'if i<4 else'NULL',index=i,seed=base+i*20,book=BOOKS[27][i]if i<4 else None)for i in range(8)];tag='owner_rule'if correct_owner_rule else'gate_more'
 cfg=dict(cell=c['cell'],settings=c,case_cap_seconds=cap,cases=cases,source_sha256=sha(R/'SOURCES_T2.json'),scientific_files={str(p.relative_to(ROOT)):sha(p)for p in(ROOT/'scripts').glob('dnam961_t2*')if p.is_file()},selection='same frozen lexicographic key/advance;946v3 forB2',rule='At least3of4 selected plants >=98%, residuals exactly ciphertext-equivalent, every returned key reencr all9, unique text exact; capped plants fail individually; every null exhaustive and0legal keys.'if correct_owner_rule else'Original frozen second-tier rule, including all8searches exhaustive.',reason='Repair an unintended all-eight-complete condition using fresh sealed cases under the owner original predeclared3of4rule. Original cohort remainsGATE_FAILS; no historical regrade and no prior L1_CP Eye run.'if correct_owner_rule else'Previously budget-deferred; original forecast/cap/rank unchanged; Eye reservations released.',utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
 write(R/f'GATE_CONFIG961_T2_MORE_{c["cell"]}.json',cfg);(R/f'GATE961_T2_MORE_{c["cell"]}.md').write_text('# Fresh second-tier gate '+c['cell']+'\n\nFrozen before generation.\n\n```json\n'+json.dumps(cfg,sort_keys=True,indent=2)+'\n```\n')
 for case in cases:
  i=case['index'];kind=case['kind'];seed=case['seed'];name=f'{c["cell"]}_{kind}{i}'
  if kind=='PLANT':ct,ans=plant(c,seed,case['book'])
  else:parent=standin(seed,{});ct,cert=structural(parent,seed+1,{});ans=dict(parent=parent,certificate=cert)
  write(G/f't2/{tag}/inputs/{name}.json',dict(ciphertext=ct));write(G/f't2/{tag}/answers/{name}.json',ans)
 with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn'))as pool:seals=list(pool.map(work,[(c,tag,x['kind'],x['index'],cap)for x in cases]))
 write(R/f'T2_MORE_GATE_SEAL_{c["cell"]}.json',dict(outputs=seals,sealed_before_grade=True,protocol_sha256=sha(R/f'GATE_CONFIG961_T2_MORE_{c["cell"]}.json')));rr=[]
 for sr in seals:
  out=read(R/sr['output']);inp=read(R/sr['input']);ans=read(R/sr['answer']);hits=out['hits']
  for h in hits:certify(c,inp['ciphertext'],h)
  accepted=[h for h in hits if h.get('accepted_v3',True)];chosen=min(accepted,key=lambda h:(h.get('parameter',[]),h.get('key',h.get('word')),h.get('advance',[])))if accepted else None;texts={digest(h['plaintext'])for h in hits};r=dict(index=sr['index'],kind=sr['kind'],keys=len(hits),capped=out['capped'],seconds=out['seconds'],output_sha256=sr['output_sha256'])
  if sr['kind']=='PLANT':
   right=sum(a==b for a,b in zip(sum(chosen['plaintext'],[]),sum(ans['plaintext'],[])))if chosen else 0;r.update(correct=right,exact=right==1027,equivalence_certified=bool(chosen),passed=bool(chosen)and right>=1007 and(len(texts)>1 or right==1027)and not out['capped'])
  else:r['passed']=not hits and not out['capped']
  rr.append(r)
 pp=[r for r in rr if r['kind']=='PLANT'];nn=[r for r in rr if r['kind']=='NULL'];passes=sum(r['passed']for r in pp)
 blocked=any(r['capped']for r in nn)or(not correct_owner_rule and any(r['capped']for r in pp));label='GATE_FAILS'if blocked else'NULL_ACCEPTS'if any(r['keys']for r in nn)else'GATE_PASSES'if passes>=3 else'GATE_FAILS';row=dict(**c,label=label,case_cap_seconds=cap,rows=rr,correct=[r['correct']for r in pp],null_keys=[r['keys']for r in nn],plants_passed=passes,corrected_owner_rule=correct_owner_rule)
 charge('stage5_additional_gate_'+c['cell'],time.monotonic()-start,workers);clock('stage5_more_checkpoint_'+c['cell'],label=label,correct=row['correct']);return row

def run():
 assert not read(R/'T2_EYE_RESULTS.json').get('stopped_on_candidate');assert not(R/'T2_ADDITIONAL_RESULTS.json').exists();rows=[];reserve=0;prior=read(R/'T2_RESULTS.json')['cells']
 for c in prior:
  if c['label']!='DEFERRED_TO_SLOT':continue
  cap=c['case_cap_seconds']
  if used()+reserve+13*cap+240>12000:rows.append(dict(**c,additional_reason='Still exceeds aggregate budget after release'));continue
  result=gate(c,cap);rows.append(result)
  if result['label']=='GATE_PASSES':reserve+=5*cap
  write(R/'T2_ADDITIONAL_RESULTS.json',dict(cells=rows,reserved_eye_seconds=reserve))
 # Original L1_CP had four exact texts,3uncappedplants and4empty exhaustive
 # nulls; use a fresh cohort to correct the extra completion condition, never
 # retroactively alter the frozen old verdict.
 c=next(c for c in prior if c['cell']=='L1_CP');cap=c['case_cap_seconds']
 if used()+reserve+13*cap+240<=12000:
  result=gate(c,cap,True);rows.append(result)
  if result['label']=='GATE_PASSES':reserve+=5*cap
 else:rows.append(dict(**c,additional_reason='Fresh owner-rule correction deferred by aggregate budget'))
 write(R/'T2_ADDITIONAL_RESULTS.json',dict(cells=rows,reserved_eye_seconds=reserve,original_results_unchanged=True));clock('stage5_additional_checkpoint',counts=dict(collections.Counter(c['label']for c in rows)))
if __name__=='__main__':run()
