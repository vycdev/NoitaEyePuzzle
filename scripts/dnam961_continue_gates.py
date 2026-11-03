"""Rolling unknown-key gates, four plants and four nulls, synthetic-only."""
from dnam961_native import *
from dnam961_fresh_sources import natural,BOOKS
from dnam961_parents import standin,structural
from dnam961_groups import legal_count,verify_groups
import concurrent.futures,multiprocessing

def scientific():
 names=['common.py','layouts.py','native.py','engine27.cpp','engine30.cpp','independent.cpp','groups.py','python949.py','sources.py','parents.py','null759.cpp','detect759.cpp','gates.py']
 names+=['moregates.py','continue_gates.py','fresh_sources.py'];return{f'scripts/dnam961_{n}':sha(ROOT/f'scripts/dnam961_{n}')for n in names}
def worker(task):
 cell,i=task;cfg=read(R/f'GATE_CONFIG961_R2_{cell["cell"]}.json');name=cell['cell']+f'_R2_{i}';ip=G/f'gate_r2/inputs/{name}.json';op=G/f'gate_r2/outputs/{name}.json';inp=read(ip);e=LayoutEngine(cell['A'],grouped=True);out=e.search(inp['ciphertext'],cell['rule'],cell['layout'],cap=cfg['case_cap_seconds']);write(op,out)
 return dict(index=i,kind='PLANT'if i<4 else'NULL',input=str(ip.relative_to(R)),answer=str((G/f'gate_r2/answers/{name}.json').relative_to(R)),output=str(op.relative_to(R)),input_sha256=sha(ip),answer_sha256=sha(G/f'gate_r2/answers/{name}.json'),output_sha256=sha(op),seconds=out['seconds'],production_calls=out['production_calls'])
def run():
 clock('stage3_fresh_source_R2_before');pilot=read(R/'PILOTS.json');ordered=[c for c in pilot['cells']if c['A']==30]+sorted([c for c in pilot['cells']if c['A']==27],key=lambda c:(c['gate_search_forecast_seconds'],IDS.index(c['layout']),RULES.index(c['rule'])));prior=read(R/'GATE_RESULTS.json')['cells'];old={r['cell']:r for r in prior};rows=[];done={r['cell']for r in read(R/'EYE_RESULTS.json')['results']};reserve_eye=sum(5*r['case_cap_seconds']for r in prior if r['label']=='GATE_PASSES'and r['cell']not in done)
 for cell in ordered:
  ident=cell['cell'];workers=clock('stage3_cell_'+ident);start=time.monotonic();forecast=cell['gate_search_forecast_seconds'];cap=min(1500,max(10,math.ceil(forecast)));need=13*cap
  if old[ident]['label']not in ['DEFERRED_TO_SLOT','FAILED_CONTROL'] or not cell['pilot_pass']:
   rows.append(old[ident]);continue
  if not cell['pilot_pass']:
   rows.append(dict(cell=ident,A=cell['A'],rule=cell['rule'],layout=cell['layout'],label=cell['label'],reason='Pilot verdict',forecast_seconds=forecast));write(R/'GATE_RESULTS.json',dict(cells=rows,reserved_eye_seconds=reserve_eye));continue
  if used()+reserve_eye+need+900>12000 or(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()+need/workers+900>12600:
   rows.append(dict(cell=ident,A=cell['A'],rule=cell['rule'],layout=cell['layout'],label='DEFERRED_TO_SLOT',reason='Measured forecast fits individual limit but frozen gate8+Eye5 reservation exceeds remaining aggregate budget; no packet generated',forecast_seconds=forecast,case_cap_seconds=cap));write(R/'GATE_RESULTS.json',dict(cells=rows,reserved_eye_seconds=reserve_eye));continue
  ci=next(i for i,c in enumerate(read(R/'CELLS.json')['cells'])if c['cell']==ident);seedbase=961290000+ci*100
  cfg=dict(cell=ident,A=cell['A'],rule=cell['rule'],layout=cell['layout'],nominal_q=parameters(cell['layout']),literal_q_alias_classes=qclasses(cell['layout']),framing='933 drop originalc0; independent deck/history/delay reset for each body, lengths98/102/117/101/136/123/118/119/113; orderE1/W1/E2/W2/E3/W3/E4/W4/E5',alphabet='abcdefghijklmnopqrstuvwxyzåäö 'if cell['A']==30 else'abcdefghijklmnopqrstuvwxyz ',key_domain=f'{cell["A"]}^6 words,82multipliers,83offsets,all nominalq; search stable order and only literal q aliases; no keyword supplied',solver='Copied942/946 exact legality-only native search, correlated route known at stable-rank label, same lazy action binding. Output grouping only by proven identical initial decks/actions; no pruning by language or grouping.',selection='lexicographic canonicalq, sixword symbols, multiplier,offset; never prefer planted answer',case_cap_seconds=cap,forecast_seconds=forecast,success='>=3/4 selected plants >=1007/1027 correct; all residuals independently certified ciphertext-equivalent; all returned keys exactly re-encrypt all nine bodies; if unique plaintext, exact required; every search exhaustive and every null zero legal keys. Caps fail gate and stay UNKNOWN for model exclusion.',cases=[dict(index=i,kind='PLANT'if i<4 else'NULL',seed=seedbase+i*10,book=BOOKS[cell['A']][i]if i<4 else None)for i in range(8)],scientific_files=scientific(),sources_sha256=sha(R/'SOURCES_R2.json'),engine_build_sha256=sha(R/'BUILD.json'),frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),sealed='all eight outputs sealed before any answer grading; input-only workers get ciphertext only; procedural separation, no OS-enforced blind claim')
  cp=R/f'GATE_CONFIG961_R2_{ident}.json';write(cp,cfg);p=R/f'GATE961_R2_{ident}.md';p.write_text('# GATE961 '+ident+'\n\nFrozen before generation. '+cfg['success']+' All settings, fresh source commitments, seeds and exact model are below.\n\n```json\n'+json.dumps(cfg,indent=2,sort_keys=True)+'\n```\n')
  ph=Physical()
  for case in cfg['cases']:
   i=case['index'];seed=case['seed'];name=ident+f'_R2_{i}'
   if i<4:
    pt,prov=natural(cell['A'],case['book'],seed);k=key(seed+1,cell['A']);rng=random.Random(seed+2);q=rng.choice(parameters(cell['layout']));ct=ph.encrypt(cell['A'],cell['rule'],pt,k,cell['layout'],q);answer=dict(key=k,q=list(q),plaintext=pt,provenance=prov)
   else:parent=standin(seed,{});ct,cert=structural(parent,seed+1,{});answer=dict(parent=parent,certificate=cert)
   write(G/f'gate_r2/inputs/{name}.json',dict(ciphertext=ct,A=cell['A'],rule=cell['rule'],layout=cell['layout']));write(G/f'gate_r2/answers/{name}.json',answer)
  with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn'))as pool:seals=list(pool.map(worker,[(cell,i)for i in range(8)]))
  sealpath=R/f'GATE_SEAL961_R2_{ident}.json';write(sealpath,dict(config_sha256=sha(cp),outputs=seals,all_eight_outputs_sealed_before_grade=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
  charge('stage3_search_'+ident,time.monotonic()-start,workers);grade_start=time.monotonic();rr=[]
  assert all(sha(ROOT/p)==v for p,v in cfg['scientific_files'].items())
  for sr in seals:
   for label in ['input','answer','output']:assert sha(R/sr[label])==sr[label+'_sha256']
   out=read(R/sr['output']);inp=read(R/sr['input']);ans=read(R/sr['answer']);cert=verify_groups(out,cell['A'],cell['rule'],cell['layout'],inp['ciphertext'],ph);hits=out['hits'];texts={digest(h['plaintext'])for h in hits};chosen=min(hits,key=lambda h:(h['q'],h['key']))if hits else None
   r=dict(index=sr['index'],kind=sr['kind'],keys=legal_count(out),physical_classes=len(hits),texts=len(texts),capped=out['capped'],seconds=out['seconds'],coverage=out['covered'],total=out['total'],output_sha256=sr['output_sha256'],group_certificate=cert)
   if sr['kind']=='PLANT':
    correct=sum(a==b for a,b in zip(sum(chosen['plaintext'],[]),sum(ans['plaintext'],[])))if chosen else 0;retained=any(ans['key']in h.get('group_keys',[h['key']])and h['plaintext']==ans['plaintext']and deck(cell['layout'],ans['key'][:6],ans['q'],ans['key'][6],ans['key'][7])==deck(cell['layout'],h['key'][:6],h['q'],h['key'][6],h['key'][7])for h in hits)
    r.update(correct=correct,total_characters=1027,exact=correct==1027,equivalence_certified=bool(hits),planted_retained=retained,passed=bool(hits)and correct>=1007 and(len(texts)>1 or correct==1027)and not out['capped'])
   else:r['passed']=not hits and not out['capped']
   rr.append(r)
  pp=[r for r in rr if r['kind']=='PLANT'];nn=[r for r in rr if r['kind']=='NULL'];passed=sum(r['passed']for r in pp)
  label='GATE_FAILS'if any(r['capped']for r in rr)else'NULL_ACCEPTS'if any(r['keys']for r in nn)else'GATE_PASSES'if passed>=3 else'GATE_FAILS'
  row=dict(protocol_version='fresh_source_R2',cell=ident,A=cell['A'],rule=cell['rule'],layout=cell['layout'],label=label,plants_passed=passed,plants_exact=sum(r['exact']for r in pp),correct=[r['correct']for r in pp],null_keys=[r['keys']for r in nn],case_cap_seconds=cap,forecast_seconds=forecast,rows=rr,seal_sha256=sha(sealpath),unknown_if_capped=any(r['capped']for r in rr));rows.append(row)
  if label=='GATE_PASSES':reserve_eye+=5*cap
  write(R/'GATE_RESULTS.json',dict(cells=rows,reserved_eye_seconds=reserve_eye,all_outputs_per_cell_sealed_before_grade=True));charge('stage3_grade_'+ident,time.monotonic()-grade_start);clock('stage3_cell_checkpoint_'+ident,label=label,correct=row['correct'],null_keys=row['null_keys'],reserved_eye_seconds=reserve_eye)
 clock('stage3_fresh_source_R2_checkpoint',counts=dict(collections.Counter(x['label']for x in rows)))
if __name__=='__main__':run()
