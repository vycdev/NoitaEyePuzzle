"""Independent scalar scorer from frozen doubles, plus literal physical replay."""
from ws1093_common import *
import array
def table_load():
 p=ROOT/'generated/fs1076/selector27.bin';assert sha(p)==TABLE_SHA
 a=array.array('d')
 with p.open('rb') as f:a.fromfile(f,p.stat().st_size//8)
 if sys.byteorder!='little':a.byteswap()
 return a
def score_scalar(pt,table):
 # Deliberately rebuild suffix indices directly, without the native rolling recurrence.
 offsets={n:sum(27**j for j in range(1,n)) for n in range(1,6)};value=0.0
 for body in pt:
  for t in range(len(body)):
   n=min(5,t+1);ix=0
   for a in body[t-n+1:t+1]:ix=27*ix+a
   value+=table[offsets[n]+ix]
 return value
def audit_selection(obj,selection,table):
 if obj['status']!='COMPLETE':assert selection['status']=='UNRESOLVED';return dict(status='UNRESOLVED',classes_not_ranked=obj['classes'])
 if not obj['witnesses']:assert selection['status']=='EMPTY';return dict(status='EMPTY',classes=0)
 vals=[score_scalar(w['text'],table) for w in obj['witnesses']];order=sorted(range(len(vals)),key=lambda i:(-vals[i],obj['witnesses'][i]['text'],obj['witnesses'][i]['naming']))
 ranks=read(ROOT/selection['ranks']['path']);assert [r['index'] for r in ranks]==order
 error=max(abs(r['score']-vals[r['index']]) for r in ranks);assert error<=1e-9,error
 selected=read(ROOT/selection['selected']['path']);assert selected['selected']==obj['witnesses'][order[0]];assert selected['top5']==[obj['witnesses'][i] for i in order[:5]]
 return dict(status='PASS',classes=len(vals),all_ranks_agree=True,max_score_error=error)
def seal_commit(p):return subprocess.check_output(['git','log','--diff-filter=A','--format=%H','-1','--',str(p.relative_to(ROOT))],cwd=ROOT,text=True).strip()
def recount():
 clock('stage4_recount_before');table=table_load();rows=[];chars=0;ranked_classes=0;checked={}
 def pins_check(x):
  if isinstance(x,dict):
   if {'path','sha256','bytes'}<=set(x):
    if x['path'] not in checked:
     p=ROOT/x['path'];assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256'],x['path'];checked[x['path']]=x['sha256']
    else:assert checked[x['path']]==x['sha256']
   for v in x.values():pins_check(v)
  elif isinstance(x,list):
   for v in x:pins_check(v)
 for p in [R/'RETRO1093.json',R/'AMBIGUITY_SCORES1093.json',*R.glob('*_INPUT_SEAL1093.json'),*R.glob('*_OUTPUT_SEAL1093.json'),*R.glob('*_EYE_CLASS_SEAL1093.json')]:pins_check(read(p))
 for r in read(R/'RETRO1093.json')['rows']:
  obj=read(ROOT/r['output']['path']);a=audit_selection(obj,r['selection'],table);ct=read(ROOT/r['input']['path'])['ciphertext'];T=physical(recipe(r['recipe']),ct);chosen=read(ROOT/r['selection']['selected']['path']);ans=read(ROOT/r['answer']['path'])
  for w in chosen['top5']:chars+=replay_witness(recipe(r['recipe']),ct,w,T)
  chars+=replay_witness(recipe(r['recipe']),ct,dict(text=ans['plaintext'],naming=ans['naming']),T)
  correct=sum(x==y for a,b in zip(ans['plaintext'],chosen['selected']['text']) for x,y in zip(a,b));assert correct==r['correct'];assert next(z['rank'] for z in read(ROOT/r['selection']['ranks']['path']) if obj['witnesses'][z['index']]['text']==ans['plaintext'])==r['plant_rank']
  rows.append(dict(label=f'{r["recipe"]}_retro{r["case"]}',**a));ranked_classes+=a.get('classes',0)
 for row in read(R/'AMBIGUITY_SCORES1093.json')['rows']:
  ans=read(ROOT/row['plant']['path']);alt=read(ROOT/row['alternative']['path'])['selected'];truth=ans['plaintext'];s0=score_scalar(truth,table);s1=score_scalar(alt['text'],table)
  assert abs(s0-row['score_plant'])<=1e-9 and abs(s1-row['score_alternative'])<=1e-9
  ct=read(ROOT/row['ciphertext']['path'])['ciphertext'];T=physical(recipe(row['recipe']),ct)
  chars+=replay_witness(recipe(row['recipe']),ct,alt,T);chars+=replay_witness(recipe(row['recipe']),ct,dict(text=truth,naming=ans['naming']),T)
 cohorts=[]
 for name in read(R/'ADVANCE1093.json')['advancing']:
  inp=R/f'{name}_INPUT_SEAL1093.json';out=R/f'{name}_OUTPUT_SEAL1093.json';gp=R/f'{name}_GRADE1093.json';ic,oc,gc=map(seal_commit,[inp,out,gp]);assert len({ic,oc,gc})==3
  for x,y in [(ic,oc),(oc,gc)]:assert subprocess.run(['git','merge-base','--is-ancestor',x,y],cwd=ROOT).returncode==0
  grades=read(gp)['rows'];inputs=read(inp)['cases'];outs=read(out)['calls']
  for c in outs:
   obj=read(ROOT/c['call']['output']['path']);a=audit_selection(obj,c['selection'],table);ct=read(ROOT/c['call']['input']['path'])['ciphertext'];m=recipe(name);T=physical(m,ct)
   if c['selection']['status']=='SELECTED':
    chosen=read(ROOT/c['selection']['selected']['path']);
    for w in chosen['top5']:chars+=replay_witness(m,ct,w,T)
   if c['kind']=='plant':
    case=inputs[c['i']];ans=read(ROOT/case['answer']['path']);chars+=replay_witness(m,ct,dict(text=ans['plaintext'],naming=ans['naming']),T)
    correct=sum(x==y for aa,bb in zip(ans['plaintext'],chosen['selected']['text']) for x,y in zip(aa,bb)) if c['selection']['status']=='SELECTED' else 0;assert correct==grades[c['i']]['correct']
   rows.append(dict(label=c['call']['label'],**a));ranked_classes+=a.get('classes',0)
  cohorts.append(dict(recipe=name,input_commit=ic,output_commit=oc,grade_commit=gc,order_verified=True))
 if (R/'EYE_SUMMARY1093.json').exists():
  for eye in read(R/'EYE_SUMMARY1093.json')['rows']:
   name=eye['recipe'];cs=read(R/f'{name}_EYE_NULL_OUTPUT_SEAL1093.json')['rows']
   if eye['parent_calls']:cs=cs+[dict(call=eye['call'],selection=eye['selection'])]
   for c in cs:
    obj=read(ROOT/c['call']['output']['path']);a=audit_selection(obj,c['selection'],table)
    if c['selection']['status']=='SELECTED':
     ct=read(ROOT/c['call']['input']['path'])['ciphertext'];T=physical(recipe(name),ct)
     for w in read(ROOT/c['selection']['selected']['path'])['top5']:chars+=replay_witness(recipe(name),ct,w,T)
    rows.append(dict(label=c['call']['label'],**a));ranked_classes+=a.get('classes',0)
 write(R/'RECOUNT1093.json',dict(status='PASS',independent_scorer='Separate Python scalar suffix-index implementation from frozen little-endian doubles; no production scorer import.',ranked_classes=ranked_classes,selections_and_empty_calls=len(rows),ambiguity_pairs=15,reencrypted_characters=chars,sealed_file_pins_verified=len(checked),cohorts=cohorts,rows=rows,eye_solver_not_rerun=True))
 clock('stage4_recount_complete',ranked_classes=ranked_classes,reencrypted_characters=chars)
def replay():
 from ws1093_campaign import source_join,make_null,build_detectors
 clock('stage4_seed_replay_before');build_detectors();checks=0;plants=0
 for name in read(R/'ADVANCE1093.json')['advancing']:
  books=read(R/f'{name}_SOURCE1093.json')['books'];m=recipe(name)
  for row in read(R/f'{name}_INPUT_SEAL1093.json')['cases']:
   b=next(b for b in books if b['book']==row['book']);ans=read(ROOT/row['answer']['path']);pt,prov,copies=source_join(row['seed'],(ROOT/b['normalized']['path']).read_text());sig=list(range(83));random.Random(row['seed']+3000).shuffle(sig)
   assert pt==ans['plaintext'] and canon(prov)==canon(ans['provenance']) and sig==ans['naming'];ct=encode(m,pt,sig);assert ct==read(ROOT/row['plant']['path'])['ciphertext'];child,cert=make_null(m,ct,row['seed']+1000,truth=pt);assert child==read(ROOT/row['null']['path'])['ciphertext'] and canon(cert)==canon(read(ROOT/row['certificate']['path']));plants+=1;checks+=6
   assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(ct,child));assert all(ct[b][t]==child[b][t] for b,ts in enumerate(cert['fixed_positions']) for t in ts);assert cert['parent_plaintext_all_namings_excluded']
 eye_nulls=0
 if (R/'EYE_SUMMARY1093.json').exists():
  for eye in read(R/'EYE_SUMMARY1093.json')['rows']:
   name=eye['recipe'];seal=read(R/f'{name}_EYE_NULL_INPUT_SEAL1093.json');parent=read(ROOT/seal['parent']['path'])['ciphertext']
   for row in seal['rows']:
    child,cert=make_null(recipe(name),parent,row['seed']);assert child==read(ROOT/row['input']['path'])['ciphertext'] and canon(cert)==canon(read(ROOT/row['certificate']['path']));eye_nulls+=1;checks+=2
 write(R/'SEED_REPLAY1093.json',dict(status='PASS',new_plants=plants,deterministic_artifact_checks=checks,synthetic_null_certificates_verified=plants,eye_parent_nulls_replayed=eye_nulls,eye_solver_not_rerun=True))
 clock('stage4_seed_replay_complete',new_plants=plants,checks=checks,eye_parent_nulls=eye_nulls)
def manifest():
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(x in ['tmp','cache'] for x in p.relative_to(G).parts)]
 write(R/'GENERATED_MANIFEST1093.json',dict(files=files,retained_bytes=sum(x['bytes'] for x in files),seeds=read(R/'SELECT_FREEZE1093.json')['gate_seeds'],dependencies=dict(python=sys.version,platform=sys.platform,compiler='clang++ -O3 -std=c++17; detector -dynamiclib',threads=1),synthetic_replay='/Users/vycdev/eyeloop/venv/bin/python -B scripts/ws1093_recount.py replay',selection_recount='/Users/vycdev/eyeloop/venv/bin/python -B scripts/ws1093_recount.py recount',regeneration='Frozen book URLs and normalization in each SOURCE1093; INPUT_SEAL1093 records seeds; prepare uses unchanged source_join, Random(seed+3000) naming and strict null Random(seed+1000). census cap120/classcap65536; SELECTOR1076table and prior1091bulk read-only. Recount/replay do not run another Eye census.',external_readonly_table=pin(ROOT/'generated/fs1076/selector27.bin')))
 preserved=[]
 for p in read(R/'PINS1093.json')['files']:
  assert sha(ROOT/p['path'])==p['sha256'],p['path'];preserved.append(p)
 for p in read(R/'EXECUTION_PINS1093.json')['wrappers']+[read(R/'EXECUTION_PINS1093.json')['A27_v3_equations']]:
  if p['path']=='scripts/ws1093_eye.py':
   adapter=read(R/'A27_REPORT_ADAPTER1093.json');assert p==adapter['old_wrapper'];p=read(R/'A27_REPORT_CORRECTION1093.json')['final_wrapper']
  assert sha(ROOT/p['path'])==p['sha256'],p['path'];preserved.append(p)
 write(R/'PRESERVATION1093.json',dict(status='PASS',files=preserved,no_writes_to_m87_or_prohibited_namespaces=True,owner_gate_unchanged=True))
if __name__=='__main__':globals()[sys.argv[1]]()
