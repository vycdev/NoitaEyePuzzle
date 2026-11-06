"""Independent all-witness replay, complete matching counts, and seal audit."""
from m88_1098_common import *
from m88_1098_independent import physical,replay_witness,independent_count,empty_certificate
import array
defs(ROOT/'scripts/ws1093_recount.py',{'table_load','score_scalar','audit_selection','seal_commit'},globals())
def recount():
 clock('stage4_recount_before');table=table_load();calls=[json.loads(s) for s in (G/'calls1098.jsonl').read_text().splitlines()];assert len({c['label'] for c in calls})==len(calls);rows=[];witnesses=0;chars=0;eye_empty=0;callmap={}
 for call in calls:
  assert pin(ROOT/call['input']['path'])==call['input'] and pin(ROOT/call['output']['path'])==call['output'];d=read(ROOT/call['input']['path']);obj=read(ROOT/call['output']['path']);m=d['recipe'];ct=d['ciphertext'];t=physical(m,ct);seen=set()
  ds={y:set(range(m['n'])) for y in set(sum(ct,[]))}
  for b,row in enumerate(ct):
   for k,y in enumerate(row):ds[y].intersection_update(t[b][k])
  assert obj['initial_domains']=={str(y):sorted(v) for y,v in ds.items()}
  for w in obj['witnesses']:
   chars+=replay_witness(m,ct,w,t);witnesses+=1;key=tuple(map(tuple,w['text']));assert key not in seen;seen.add(key)
  cnt=independent_count(m,ct,t,cap=1)
  if cnt['status']=='EXACT':assert cnt['classes']==len(seen) if obj['status']=='COMPLETE' else cnt['classes']>=len(seen)
  root=None
  if '_eye_' in call['label'] and obj['status']=='COMPLETE' and not obj['witnesses']:
   root=empty_certificate(m,ct);assert root is not None;eye_empty+=1
  rows.append(dict(label=call['label'],status=obj['status'],classes=len(seen),independent_count=cnt,all_witnesses_reencrypt=True,eye_empty_unary_glyph=root['glyph'] if root else None));callmap[call['label']]=call
 selections=[];packets=[];cohorts=[];gradechars=0
 def audit(sw,ct,keys):
  rs=read(ROOT/sw['members']['path']);assert [r['key'] for r in rs]==keys;expected={};complete=True
  for r in rs:
   call=r['call'];assert call==callmap[call['label']];d=read(ROOT/call['input']['path']);assert d['ciphertext']==ct and d['recipe']['key']==r['key'];assert call['cap_seconds']==120 and call['class_cap']==65536;obj=read(ROOT/call['output']['path']);complete=complete and obj['status']=='COMPLETE'
   if obj['status']!='COMPLETE':continue
   for w in obj['witnesses']:
    k=tuple(map(tuple,w['text']));v=dict(w,member_key=r['key'])
    if k not in expected or (v['naming'],v['member_key'])<(expected[k]['naming'],expected[k]['member_key']):expected[k]=v
  union=read(ROOT/sw['union']['path']);assert union['witnesses']==sorted(expected.values(),key=lambda w:(w['text'],w['naming'],w['member_key']));assert (union['status']=='COMPLETE')==complete
  ar=audit_selection(union,sw['selection'],table);selections.append(dict(label=sw['label'],**ar));packets.append(dict(label=sw['label'],members=len(rs),status_counts=sw['status_counts'],whole_key_space_verified=True))
 def ancestor(a,b):
  x,y=map(seal_commit,[a,b]);assert x and y and x!=y;assert subprocess.run(['git','merge-base','--is-ancestor',x,y],cwd=ROOT).returncode==0;return dict(before=str(a.relative_to(ROOT)),after=str(b.relative_to(ROOT)),before_commit=x,after_commit=y)
 for name in read(R/'GATE_SELECTION1098.json')['eligible']:
  f=read(R/f'{name}_FREEZE1098.json');inputs=read(R/f'{name}_INPUT_SEAL1098.json')['cases'];outs=read(R/f'{name}_OUTPUT_SEAL1098.json')['calls'];g=read(R/f'{name}_GRADE1098.json')
  for suffix1,suffix2 in [('FREEZE','INPUT_SEAL'),('INPUT_SEAL','OUTPUT_SEAL'),('OUTPUT_SEAL','GRADE')]:cohorts.append(ancestor(R/f'{name}_{suffix1}1098.json',R/f'{name}_{suffix2}1098.json'))
  for c in outs:
   inp=inputs[c['i']];ct=read(ROOT/inp[c['kind']]['path'])['ciphertext'];audit(c['sweep'],ct,f['member_keys'])
   if c['kind']=='plant':
    ans=read(ROOT/inp['answer']['path']);chosen=read(ROOT/c['sweep']['selection']['selected']['path'])['selected'] if c['sweep']['selection']['status']=='SELECTED' else None;correct=sum(a==b for x,y in zip(ans['plaintext'],chosen['text']) for a,b in zip(x,y)) if chosen else 0;assert correct==g['rows'][c['i']]['correct'];gradechars+=sum(map(len,ans['plaintext']))
  for pin_ in f['execution_pins']+[f['census'],f['selector_code']]:assert pin(ROOT/pin_['path'])==pin_
 for name in read(R/'PROPOSALS1098.json')['kept']:
  p=R/f'{name}_PILOT1098.json'
  if not p.exists():continue
  for r in read(p)['rows']:
   obj=read(ROOT/r['call']['output']['path']);a=audit_selection(obj,r['selection'],table);selections.append(dict(label=r['call']['label'],**a))
 for name in read(R/'GATES1098.json')['gated']:
  eye=read(R/f'{name}_EYE1098.json');f=read(R/f'{name}_FREEZE1098.json');ni=read(R/f'{name}_EYE_NULL_INPUT_SEAL1098.json');no=read(R/f'{name}_EYE_NULL_OUTPUT_SEAL1098.json')
  for a,b in [('GRADE','EYE_FREEZE'),('EYE_FREEZE','EYE_NULL_INPUT_SEAL'),('EYE_NULL_INPUT_SEAL','EYE_NULL_OUTPUT_SEAL')]:cohorts.append(ancestor(R/f'{name}_{a}1098.json',R/f'{name}_{b}1098.json'))
  for c in no['rows']:audit(c['sweep'],read(ROOT/ni['rows'][c['i']]['input']['path'])['ciphertext'],f['member_keys'])
  if eye['parent_sweeps']:
   cohorts.append(ancestor(R/f'{name}_EYE_NULL_OUTPUT_SEAL1098.json',R/f'{name}_EYE_CLASS_SEAL1098.json'));sw=read(R/f'{name}_EYE_CLASS_SEAL1098.json')['sweep'];audit(sw,read(ROOT/ni['parent']['path'])['ciphertext'],f['member_keys'])
  if eye.get('readout'):
   for r in read(ROOT/eye['readout']['path'])['rows']:
    call=next(q['call'] for q in read(ROOT/eye['sweep']['members']['path']) if q['key']==r['key']);obj=read(ROOT/call['output']['path']);a=audit_selection(obj,r['selection'],table);selections.append(dict(label=call['label']+'_readout',**a))
 rp=G/'independent_call_counts.json';write(rp,dict(rows=rows));write(R/'RECOUNT1098.json',dict(status='PASS',production_calls=len(calls),all_complete=all(c['status']=='COMPLETE' for c in calls),duplicate_labels=0,witnesses=witnesses,reencrypted_characters=chars,independent_exact_calls=sum(r['independent_count']['status']=='EXACT' for r in rows),eye_empty_unary_certificates=eye_empty,ranked_classes=sum(r.get('classes',0) for r in selections),selection_checks=len(selections),independent_call_details=pin(rp),packets=packets,protocol_commit_order=cohorts,scorer='Independent scalar suffix index from exact frozen doubles; no native scorer import.',decoder='Independent bank and scalar clock/chart reconstruction; every emitted witness decoded and literally reencrypted.',eye_solver_not_rerun=True))
 clock('stage4_recount_complete',calls=len(calls),witnesses=witnesses,reencrypted_characters=chars,eye_empty_certificates=eye_empty);checkpoint('independent all-witness reencryption, matching counts and protocol ancestry')
def replay():
 from m88_1098_source import source_join,encode,make_null,build_detectors,member,NAMES,SIZES
 clock('stage4_seed_replay_before');build_detectors();plants=0;checks=0;eye_nulls=0
 for r in read(R/'SCREEN1098.json')['rows']:
  for c in r['cases']:
   d=read(ROOT/c['artifact']['path']);book=next(b for b in read(R/'development_SOURCE1098.json')['books'] if b['book']==d['book']);pt,prov,copies=source_join(d['seed'],(ROOT/book['normalized']['path']).read_text());key=random.Random(d['key_seed']).randrange(SIZES[NAMES.index(r['id'])]);m=member(r['id'],key);sig=list(range(83));random.Random(d['naming_seed']).shuffle(sig);assert m==d['recipe'] and pt==d['plaintext'] and canon(prov)==canon(d['provenance']) and copies==[tuple(v) for v in d['copies']] and sig==d['naming'] and encode(m,pt,sig)==d['ciphertext'];plants+=1;checks+=6
 for name in read(R/'GATE_SELECTION1098.json')['eligible']:
  f=read(R/f'{name}_FREEZE1098.json');assert random.Random(f['draw_seed']).sample(f['member_keys'],4)==f['plant_keys'];checks+=1;books=read(R/f'{name}_SOURCE1098.json')['books']
  for c in read(R/f'{name}_INPUT_SEAL1098.json')['cases']:
   ans=read(ROOT/c['answer']['path']);book=next(b for b in books if b['book']==c['book']);pt,prov,copies=source_join(c['seed'],(ROOT/book['normalized']['path']).read_text());sig=list(range(83));random.Random(c['seed']+3000).shuffle(sig);m=member(name,f['plant_keys'][c['i']]);ct=encode(m,pt,sig);assert pt==ans['plaintext'] and canon(prov)==canon(ans['provenance']) and sig==ans['naming'] and ct==read(ROOT/c['plant']['path'])['ciphertext'];child,cert=make_null(m,ct,c['seed']+1000,truth=pt);assert child==read(ROOT/c['null']['path'])['ciphertext'] and canon(cert)==canon(read(ROOT/c['certificate']['path']));plants+=1;checks+=6
  p=R/f'{name}_EYE_NULL_INPUT_SEAL1098.json'
  if p.exists():
   ni=read(p);parent=read(ROOT/ni['parent']['path'])['ciphertext']
   for c in ni['rows']:
    child,cert=make_null(member(name,f['member_keys'][0]),parent,c['seed']);assert child==read(ROOT/c['input']['path'])['ciphertext'] and canon(cert)==canon(read(ROOT/c['certificate']['path']));eye_nulls+=1;checks+=2
 write(R/'SEED_REPLAY1098.json',dict(status='PASS',plants=plants,development_plants=48,fresh_gate_plants=12,checks=checks,eye_parent_nulls=eye_nulls,eye_solver_not_rerun=True));clock('stage4_seed_replay_complete',plants=plants,checks=checks,eye_nulls=eye_nulls);checkpoint('seed replay every development and fresh gate plant, plus strict Eye nulls')
def manifest():
 import importlib.metadata
 preserved=[]
 for p in read(R/'PINS1098.json')['files']:
  assert pin(ROOT/p['path'])==p,p['path'];preserved.append(p)
 write(R/'PRESERVATION1098.json',dict(status='PASS',files=preserved,owner_gate_unchanged=True,no_scientific_access_to_prohibited_lanes=True))
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(x in ['tmp','cache'] for x in p.relative_to(G).parts)];parts=[]
 for i in range(0,len(files),1500):
  p=R/f'GENERATED_MANIFEST1098_PART{i//1500}.json';write(p,dict(files=files[i:i+1500]));parts.append(pin(p))
 write(R/'GENERATED_MANIFEST1098.json',dict(parts=parts,file_count=len(files),retained_bytes=sum(p['bytes'] for p in files),dependencies=dict(python=sys.version,numpy=importlib.metadata.version('numpy'),platform=sys.platform,threads=1,compiler='clang++ -O3 -std=c++17; detectors dynamiclib'),external_readonly_table=pin(ROOT/'generated/fs1076/selector27.bin'),public_sources='Exact URL/raw/normalized hashes and source-only rejections in each SOURCE1098.json; fetch normalization in pinnedct1085_sources.py.',replay=PY+' -B scripts/m88_1098_recount.py replay',recount=PY+' -B scripts/m88_1098_recount.py recount',regeneration='Frozen seeds in CANDIDATES_FREEZE/FAMILY_FREEZE/INPUT_SEAL; keyword banks and clocks in m88_1098_models.py. No sealed production stage or Eye solver replay is authorized. Every generated artifact retained by hash/size.'))
if __name__=='__main__':globals()[sys.argv[1]]()
