"""Independent scalar selection recount and physical puzzle-key replay."""
from bs1094_common import *
import array
from functools import lru_cache
from bs1094_family import member
from bs1094_sweep import sweep_rows
# Definition-only imports avoid every historical directory side effect.
defs(ROOT/'scripts/ws1093_recount.py',{'table_load','score_scalar','audit_selection','seal_commit'},globals())
defs(ROOT/'scripts/m87_1091_recount.py',{'independent_count'},globals())
def recount():
 clock('stage5_recount_before');table=table_load();rows=[];chars=0;ranked_classes=0;cohorts=[];call_rows=[]
 # Every actual call, including report-only pilot, is independently counted.
 calls=[json.loads(s) for s in (G/'calls1094.jsonl').read_text().splitlines()]
 for call in calls:
  ip=ROOT/call['input']['path'];op=ROOT/call['output']['path'];assert sha(ip)==call['input']['sha256'] and sha(op)==call['output']['sha256'];d=read(ip);obj=read(op);m=d['recipe'];ct=d['ciphertext'];T=physical(m,ct);ic=independent_count(m,ct,T,cap=1)
  if ic['status']=='EXACT':
   if obj['status']=='COMPLETE':assert ic['classes']==obj['classes'],call['label']
   else:assert ic['classes']>=obj['classes'],call['label']
  call_rows.append(dict(label=call['label'],status=call['status'],production_classes=call['classes'],independent=ic))
 def audit(label,obj,sel,ct,m=None):
  nonlocal chars,ranked_classes
  row=audit_selection(obj,sel,table);rows.append(dict(label=label,**row));ranked_classes+=row.get('classes',0)
  if sel['status']=='SELECTED':
   chosen=read(ROOT/sel['selected']['path'])
   for w in chosen['top5']:
    wm=m if m is not None else member(w['member_pair']);chars+=replay_witness(wm,ct,w,physical(wm,ct))
 def pincheck(x):
  if isinstance(x,dict):
   if {'path','sha256','bytes'}<=set(x):assert pin(ROOT/x['path'])==x,x['path']
   for v in x.values():pincheck(v)
  elif isinstance(x,list):
   for v in x:pincheck(v)
 for name in ['RESIST','FAMILY']:
  inp=R/f'{name}_INPUT_SEAL1094.json';out=R/f'{name}_OUTPUT_SEAL1094.json';gp=R/f'{name}_GRADE1094.json'
  if not out.exists():continue
  for p in [inp,out]:pincheck(read(p))
  commits=list(map(seal_commit,[inp,out,gp]));assert len(set(commits))==3
  for x,y in zip(commits,commits[1:]):assert subprocess.run(['git','merge-base','--is-ancestor',x,y],cwd=ROOT).returncode==0
  cohorts.append(dict(name=name,input_commit=commits[0],output_commit=commits[1],grade_commit=commits[2],order_verified=True))
  inputs=read(inp)['cases'];grade=read(gp)['rows']
  for c in read(out)['calls']:
   if name=='RESIST':
    obj=read(ROOT/c['call']['output']['path']);ct=read(ROOT/c['call']['input']['path'])['ciphertext'];audit(c['call']['label'],obj,c['selection'],ct,recipe('RESIST'));sel=c['selection']
   else:
    sw=c['sweep'];obj=read(ROOT/sw['union']['path']);ct=read(ROOT/sweep_rows(sw)[0]['call']['input']['path'])['ciphertext'];audit(sw['label'],obj,sw['selection'],ct);sel=sw['selection']
    # Rebuild the union independently, including canonical duplicate representatives.
    expected={}
    for r in sweep_rows(sw):
     if r['call']['status']!='COMPLETE':continue
     for w in read(ROOT/r['call']['output']['path'])['witnesses']:
      v=dict(w,member_pair=r['pair'],member_name=r['call']['recipe']);key=tuple(map(tuple,w['text']))
      if key not in expected or (v['naming'],v['member_name'])<(expected[key]['naming'],expected[key]['member_name']):expected[key]=v
    assert obj['witnesses']==sorted(expected.values(),key=lambda w:(w['text'],w['naming'],w['member_name']))
   if c['kind']=='plant':
    ans=read(ROOT/inputs[c['i']]['answer']['path']);m=recipe('RESIST') if name=='RESIST' else member(ans['member_pair']);chars+=replay_witness(m,ct,dict(text=ans['plaintext'],naming=ans['naming']),physical(m,ct));selected=read(ROOT/sel['selected']['path'])['selected'] if sel['status']=='SELECTED' else None;correct=sum(x==y for a,b in zip(ans['plaintext'],selected['text']) for x,y in zip(a,b)) if selected else 0;assert correct==grade[c['i']]['correct']
 # Pilot choices are also selections and must be independently checked.
 if (R/'PILOT1094.json').exists():
  for row in read(R/'PILOT1094.json')['rows']:
   d=read(ROOT/row['call']['input']['path']);audit(row['call']['label'],read(ROOT/row['call']['output']['path']),row['selection'],d['ciphertext'],d['recipe'])
 if (R/'RESIST_EYE1094.json').exists():
  eye=read(R/'RESIST_EYE1094.json');cs=read(R/'RESIST_EYE_NULL_OUTPUT_SEAL1094.json')['rows']
  if eye.get('parent_calls'):cs=cs+[dict(call=eye['call'],selection=eye['selection'])]
  for c in cs:
   d=read(ROOT/c['call']['input']['path']);audit(c['call']['label'],read(ROOT/c['call']['output']['path']),c['selection'],d['ciphertext'],d['recipe'])
 for p in [R/'FAMILY_EYE_NULL_OUTPUT_SEAL1094.json',R/'FAMILY_EYE_CLASS_SEAL1094.json']:
  if not p.exists():continue
  sws=[q['sweep'] for q in read(p)['rows']] if 'NULL' in p.name else [read(p)['sweep']]
  for sw in sws:
   ct=read(ROOT/sweep_rows(sw)[0]['call']['input']['path'])['ciphertext'];audit(sw['label'],read(ROOT/sw['union']['path']),sw['selection'],ct)
 if (R/'FAMILY_EYE1094.json').exists():
  eye=read(R/'FAMILY_EYE1094.json')
  if eye.get('readout'):
   for row in read(ROOT/eye['readout']['path'])['rows']:
    call=next(r['call'] for r in sweep_rows(eye['sweep']) if r['pair']==row['pair']);ct=read(ROOT/call['input']['path'])['ciphertext'];audit('eye_per_member_'+call['recipe'],read(ROOT/call['output']['path']),row['selection'],ct,member(row['pair']))
 rp=G/'independent_call_counts.json';write(rp,dict(rows=call_rows));write(R/'RECOUNT1094.json',dict(status='PASS',all_selections=len(rows),ranked_classes=ranked_classes,reencrypted_characters=chars,independent_calls=len(call_rows),exact_independent_calls=sum(r['independent']['status']=='EXACT' for r in call_rows),count_details=pin(rp),selection_rows=rows,cohorts=cohorts,eye_solver_not_rerun=True,scorer='Directsuffixindexfromfrozendoubles;no productionscorer import',cipher_replay='Independentphysicalbankchartreconstructionandliteralallninebodyreencryption'))
 clock('stage5_recount_complete',ranked_classes=ranked_classes,reencrypted_characters=chars,calls=len(calls))
def replay():
 from bs1094_campaign import source_join,make_null,build_detectors
 clock('stage5_seed_replay_before');build_detectors();plants=0;checks=0;eye_nulls=0
 for name in ['RESIST','FAMILY']:
  path=R/f'{name}_INPUT_SEAL1094.json'
  if not path.exists():continue
  books=read(R/f'{name}_SOURCE1094.json')['books']
  for row in read(path)['cases']:
   b=next(b for b in books if b['book']==row['book']);ans=read(ROOT/row['answer']['path']);pt,prov,copies=source_join(row['seed'],(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(row['seed']+3000).shuffle(sig);m=recipe('RESIST') if name=='RESIST' else member(ans['member_pair']);assert pt==ans['plaintext'] and canon(prov)==canon(ans['provenance']) and sig==ans['naming'];ct=encode(m,pt,sig);assert ct==read(ROOT/row['plant']['path'])['ciphertext'];child,cert=make_null(m,ct,row['seed']+1000,truth=pt);assert child==read(ROOT/row['null']['path'])['ciphertext'] and canon(cert)==canon(read(ROOT/row['certificate']['path']));plants+=1;checks+=6
   assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(ct,child));assert all(ct[b][t]==child[b][t] for b,ts in enumerate(cert['fixed_positions']) for t in ts);assert cert['parent_plaintext_all_namings_excluded'];checks+=2
 for name in ['RESIST','FAMILY']:
  p=R/f'{name}_EYE_NULL_INPUT_SEAL1094.json'
  if not p.exists():continue
  seal=read(p);parent=read(ROOT/seal['parent']['path'])['ciphertext'];m=recipe('RESIST') if name=='RESIST' else member(read(R/'FAMILY_FREEZE1094.json')['member_pairs'][0])
  for row in seal['rows']:
   child,cert=make_null(m,parent,row['seed']);assert child==read(ROOT/row['input']['path'])['ciphertext'] and canon(cert)==canon(read(ROOT/row['certificate']['path']));eye_nulls+=1;checks+=2
 if (R/'FAMILY_FREEZE1094.json').exists():
  f=read(R/'FAMILY_FREEZE1094.json');pairs=[tuple(p) for p in f['member_pairs']];six=[tuple(p) for p in f['excluded_plant_pairs']];draw=random.Random(f['draw_seed']).sample([p for p in pairs if p not in six],4);assert [list(p) for p in draw]==f['plant_pairs'];checks+=1
 write(R/'SEED_REPLAY1094.json',dict(status='PASS',new_plants=plants,deterministic_artifact_checks=checks,synthetic_null_certificates_verified=plants,eye_parent_nulls_replayed=eye_nulls,eye_solver_not_rerun=True));clock('stage5_seed_replay_complete',plants=plants,checks=checks,eye_nulls=eye_nulls)
def manifest():
 import importlib.metadata
 preserved=[]
 for p in read(R/'PINS1094.json')['files']:
  assert pin(ROOT/p['path'])==p,p['path'];preserved.append(p)
 write(R/'PRESERVATION1094.json',dict(status='PASS',files=preserved,no_writes_to_prohibited_scientific_namespaces=True,owner_gate_unchanged=True))
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(x in ['tmp','cache'] for x in p.relative_to(G).parts)]
 parts=[]
 for i in range(0,len(files),2500):
  part=R/f'GENERATED_MANIFEST1094_PART{i//2500}.json';write(part,dict(files=files[i:i+2500]));parts.append(pin(part))
 write(R/'GENERATED_MANIFEST1094.json',dict(file_parts=parts,file_count=len(files),retained_bytes=sum(p['bytes'] for p in files),dependencies=dict(python=sys.version,numpy=importlib.metadata.version('numpy'),platform=sys.platform,compiler='clang++ -O3 -std=c++17; detector -dynamiclib',threads=1),source_regeneration='URLs and exact normalization in SOURCE1094; seeds in INPUT_SEAL1094; source_join Random(seed), naming Random(seed+3000), strict null Random(seed+1000). No source/outcome redraw.',synthetic_replay=PY+' -B scripts/bs1094_recount.py replay',selection_recount=PY+' -B scripts/bs1094_recount.py recount',definition_replay='Reduced exhaustive8!naming checks and351bank signatures in scripts/bs1094_family.py definition; do not rerun sealed production stages.',external_readonly_table=pin(ROOT/'generated/fs1076/selector27.bin'),eye_regeneration='No Eye solver replay authorized; original single sweeps retained by hash.'))
if __name__=='__main__':globals()[sys.argv[1]]()
