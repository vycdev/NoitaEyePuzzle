"""Fresh sealed supplied-opening puzzle gate; no Eye packet access."""
from cb1129_sources import *
from cb1129_language import select_complete
IDS=sorted(r['uid'] for r in read(R/'MEMBERS1129.json'))

def freeze():
 clock('stage3_before');assert read(R/'PRICE1129.json')['PRICED'];assert read(R/'REPLAY1129.json')['status']=='PASS'
 runtime=[pin(ROOT/'scripts'/n) for n in ['cb1129_common.py','cb1129_runner.py','cb1129_native.cpp','cb1129_sources.py','cb1129_language.py','cb1129_gate.py']]
 write(R/'GATE_FREEZE1129.json',dict(status='FROZEN_BEFORE_SOURCE_OR_FRESH_PLANTS',rung=151,shape=SHAPE,members=IDS,models=pin(R/'MEMBERS1129.json'),runtime=runtime,binary=pin(G/'batch'),source_builder=pin(ROOT/'scripts/ks1119_sources.py'),reservations=pin(R/'RESERVATIONS1129.json'),source_candidates=GATE_CANDIDATES,seeds=list(range(1129400000,1129400004)),null_seeds=list(range(1129450000,1129450004)),prior='Uniform40member by Random(seed).choice(sortedIDs); random83naming; balanced shuffled9/9/9map; four distinct reserved prose books.',source='Exact1119joined-prose builder, explicit joins2/5/9/20/24/28/32/36/49; frozen first49mask and36forks. Not continuous prose.',caps=dict(true_seconds=60,null_seconds=10,nodes=10000000),selection='Maximum unchangedSELECTOR1076 over all complete canonical keys across40members. Deterministic text/uid/naming/map ties. Nulls scored identically. A capped member makes full selection unresolved.',success='At least3of4:all40decisive, selected>=98%correct, residuals certified by a legal key exactly reencrypting all messages; planted key also reencrypts. All4matched strict nulls must be readable-free with all40decisive. Models whose plaintext is unique require exact plaintext. No language pruning. Crib-conditioned gate is weaker than unknown-plaintext recovery.',owner_gate_sha256=read(R/'PINS1129.json')['owner_gate_sha256'],selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),budget_seconds=1200,Eye_reads=0))
 checkpoint('stage3 freeze fresh 151-rung crib-conditioned owner gate')

def inputs():
 clock('stage3_inputs_before');f=read(R/'GATE_FREEZE1129.json');sources=[];attempts=[]
 for b in f['source_candidates']:
  try:sources.append(fetch(b));print('GATE_SOURCE',b,sources[-1]['title'],flush=True)
  except Exception as ex:attempts.append(dict(book=b,error=repr(ex)));print('SOURCE_SKIP',b,type(ex).__name__,flush=True)
  if len(sources)==4:break
 assert len(sources)==4,'Time/data limit before four distinct qualified prose books'
 write(R/'GATE_SOURCES1129.json',dict(books=sources,used_ids=[s['book'] for s in sources],attempts=attempts));members={r['uid']:r['model'] for r in read(R/'MEMBERS1129.json')};cases=[];nulls=[]
 for i,seed in enumerate(f['seeds']):
  clock('stage3_parent_before',case=i);uid=random.Random(seed).choice(IDS);a=fragmented(members[uid],seed,[sources[i]['book']]);a['member_uid']=uid;ans=G/f'gate_prose/answer{i}.json';write(ans,a);p=G/f'gate_prose/plant{i}.json';write(p,dict(ciphertext=a['ciphertext'],crib=[r[:n] for r,n in zip(a['plaintext'],SHAPE)],seed=seed));cases.append(dict(case=i,seed=seed,packet=pin(p),answer=pin(ans),books=a['books'],joins=BOUNDS[1:],parent_qualifies=True))
 prepare_nulls()
 for i,seed in enumerate(f['null_seeds']):
  x=read(ROOT/cases[i]['packet']['path']);ct,cert=strict_null(x['ciphertext'],seed);p=G/f'gate_prose/null{i}.json';write(p,dict(ciphertext=ct,crib=x['crib'],certificate=cert));nulls.append(dict(case=i,seed=seed,packet=pin(p),certificate=cert))
 write(R/'GATE_INPUT_SEAL1129.json',dict(cases=cases,nulls=nulls,before_calls=True,separation='Generator subprocess writes answers; search and selector receive packets and keys only. Same-executor procedural separation, no OS-isolation claim. Selected outputs pushed before evaluator opens answers.'))
 # Do not mutate the already-frozen reservation descriptor. Usage is a separate receipt.
 write(R/'SOURCE_USAGE1129.json',dict(used_ids=[s['book'] for s in sources],reservations=pin(R/'RESERVATIONS1129.json'),seeds=f['seeds']))
 clock('stage3_inputs_sealed');checkpoint('stage3 fresh plants and matched strict null input seals')

def calls():
 clock('stage3_calls_before');seal=read(R/'GATE_INPUT_SEAL1129.json');members=read(R/'MEMBERS1129.json');blocks=[]
 for kind,key in [('true','cases'),('null','nulls')]:
  for i,p in enumerate(seal[key]):
   x=read(ROOT/p['packet']['path'])
   for row in sorted(members,key=lambda r:r['uid']):blocks.append((row['model'],x['ciphertext'],[dict(label=f'{kind}_{i}_{row["uid"]}',crib=x['crib'],seconds=60 if kind=='true' else 10)]))
 rows,rec=run_blocks(blocks,'fresh_gate',deadline=time.perf_counter()+read(R/'GATE_FREEZE1129.json')['budget_seconds'],allow_partial=True);write(R/'GATE_OUTPUT_SEAL1129.json',dict(output=rec['output'],receipt=rec,calls=len(rows),before_answers=True));clock('stage3_outputs_sealed',calls=len(rows));checkpoint('stage3 seal all 320 gate outputs before answer access')

def select():
 clock('stage3_select_before_answers');seal=read(R/'GATE_INPUT_SEAL1129.json');raw=read(R/'GATE_OUTPUT_SEAL1129.json');rows=[json.loads(s) for s in (ROOT/raw['output']['path']).read_text().splitlines()];members={r['uid']:r['model'] for r in read(R/'MEMBERS1129.json')};selections=[]
 for kind,key in [('true','cases'),('null','nulls')]:
  for i,p in enumerate(seal[key]):
   ct=read(ROOT/p['packet']['path'])['ciphertext'];winners=[];readable=0;rr=[r for r in rows if r['label'].startswith(f'{kind}_{i}_')]
   for r in rr:
    uid=int(r['label'].split('_')[-1])
    if r['status']=='CAPPED':continue
    s=select_complete(members[uid],ct,r);readable+=s['readable_candidates']
    if s['selected']:
     one=s['selected'];tie=(-one['score'],sum(one['plaintext'],[]),uid,one['key']['inverse_naming'],one['key']['h']);winners.append((tie,dict(uid=uid,**one)))
   winner=min(winners,key=lambda x:x[0])[1] if winners else None;p=G/f'gate_prose/selection_{kind}{i}.json';write(p,dict(selected=winner,readable_candidates=readable));selections.append(dict(kind=kind,case=i,selected=pin(p),readable_candidates=readable,all40decisive=len(rr)==40 and all(r['status']!='CAPPED' for r in rr)))
 write(R/'GATE_SELECTION_SEAL1129.json',dict(selections=selections,before_answer_access=True,outputs=pin(R/'GATE_OUTPUT_SEAL1129.json'),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json')));clock('stage3_selection_sealed');checkpoint('stage3 seal fixed-selector choices before answer reveal')

def grade():
 clock('stage3_grade_before');f=read(R/'GATE_FREEZE1129.json');assert all(sha(ROOT/p['path'])==p['sha256'] for p in f['runtime']);assert sha(ROOT/f['binary']['path'])==f['binary']['sha256'];seal=read(R/'GATE_INPUT_SEAL1129.json');sel=read(R/'GATE_SELECTION_SEAL1129.json');members={r['uid']:r['model'] for r in read(R/'MEMBERS1129.json')};plants=[]
 for i,p in enumerate(seal['cases']):
  a=read(ROOT/p['answer']['path']);choice=next(s for s in sel['selections'] if s['kind']=='true' and s['case']==i);selected=read(ROOT/choice['selected']['path'])['selected'];correct=0;valid=False;residual=[]
  assert encrypt(a['model'],a['plaintext'],a['naming'],a['h'])==a['ciphertext']
  if selected:
   key=selected['key'];deck=[key['inverse_naming'].index(s) for s in range(83)];valid=encrypt(members[selected['uid']],selected['plaintext'],deck,key['h'])==a['ciphertext'];correct=sum(x==y for r,s in zip(a['plaintext'],selected['plaintext']) for x,y in zip(r,s));residual=[dict(body=b,clock=t,planted=x,selected=y) for b,(r,s) in enumerate(zip(a['plaintext'],selected['plaintext'])) for t,(x,y) in enumerate(zip(r,s)) if x!=y]
  success=choice['all40decisive'] and correct>=math.ceil(.98*sum(L)) and valid
  plants.append(dict(case=i,true_uid=a['member_uid'],selected_uid=selected['uid'] if selected else None,correct=correct,total=sum(L),exact=correct==sum(L),accuracy=correct/sum(L),reencrypts=valid,equivalence_certified=valid,residuals=residual,all40decisive=choice['all40decisive'],success=success,selection=choice['selected']))
 nulls=[dict(case=c['case'],all40decisive=c['all40decisive'],readable_candidates=c['readable_candidates'],readable_free=c['all40decisive'] and c['readable_candidates']==0) for c in sel['selections'] if c['kind']=='null'];successes=sum(p['success'] for p in plants);passed=successes>=3 and all(n['readable_free'] for n in nulls)
 write(R/'GATE1129.json',dict(status='PASS' if passed else 'FAIL',passed=passed,successes=successes,plants=plants,nulls=nulls,kind='Crib-conditioned, weaker than unknown-plaintext recovery.',owner_gate_unchanged=True,Eye_authorized=passed,Eye_reads=0));clock('stage3_complete',successes=successes,passed=passed);checkpoint('stage3 grade fresh gate exact reencryption equivalence and nulls')
if __name__=='__main__':dict(freeze=freeze,inputs=inputs,calls=calls,select=select,grade=grade)[sys.argv[1]]()
