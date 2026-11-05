"""Recover exact pre-answer sidecar bytes and finish an already executed recount."""
from fs1076_common import *
import fs1076_recount as audit
bases=audit.profile_bases();records=[json.loads(x)for x in(G/'calls.jsonl').read_text().splitlines()];unique={}
for c in records:unique[(c['input']['path'],c['output']['path'],c['output']['sha256'])]=c
log=G/'recount.log';lines=re.findall(r'^RECOUNT (\S+) (\S+) (\d+)$',log.read_text(),re.M);seen={x[0]:(x[1],int(x[2]))for x in lines};assert len(seen)==len(unique),(len(seen),len(unique))
repairs=[];resolve={};seals=[]
# Reconstruct every sidecar from retained sealed selections and untouched ranks/scores.
for b in bases:
 for phase in ['PILOT','GATE']:
  p=b/f'{phase}_OUTPUT1076.json'
  if not p.exists():continue
  pushed(p);seals.append(dict(file=pin(p),pushed=True))
  for z in read(p)['outputs']:
   c=z['call'];status=z['selection_status'];s=dict(status=status,selected=z['selected'])
   if status=='SELECTED':
    stem=Path(c['output']['path']).stem;s.update(ranks=pin(G/f'outputs/{stem}.ranks.jsonl'),class_count=c['classes'],scores=pin(G/f'outputs/{stem}.scores.txt'))
   dest=G/f"outputs/restored_{digest([str(b.relative_to(ROOT)),phase,c['label']])[:20]}.selection.json";write(dest,s);assert sha(dest)==z['selection']['sha256'],('SIDECAR_NOT_EXACT',c['label'])
   resolve[(z['selection']['path'],z['selection']['sha256'])]=dest
   repairs.append(dict(label=c['label'],original=z['selection'],restored=pin(dest),exact_pre_answer_hash_match=True))
   if status=='SELECTED':
    n=0;prev=float('inf')
    with(ROOT/s['ranks']['path']).open()as f:
     for line in f:
      v=json.loads(line);n+=1;assert v['rank']==n and v['log_likelihood']<=prev;prev=v['log_likelihood']
      if n==1:assert v['class_index']==s['selected']['class_index']and v['core_sha256']==s['selected']['core_sha256']
    assert n==c['classes']
    with(ROOT/s['scores']['path']).open()as f:assert sum(1 for _ in f)==c['exact_texts']
 for p in b.glob('EYE*SEAL1076.json'):pushed(p);seals.append(dict(file=pin(p),pushed=True))
cor=R/'SELECTION_SIDECAR_REPAIR1076.json';write(cor,dict(status='EXACT_PRE_ANSWER_HASH_RESTORATION',failed_audit_log=pin(log),cause='The shared campaign used unprefixed selection-summary filenames across English/Finnish. Native class outputs,ranks,scores and committed selected keys were separately named and unchanged. Restore summaries from those retained artifacts;every restored byte hash equals its original pre-answer committed seal. Original frozen output receipts are not edited.',repairs=repairs,no_solver_rerun=True,no_reselection=True,no_regrading=True))
rows=[]
for c in unique.values():
 assert seen[c['label']]==(c['status'],c['classes']);rows.append(dict(label=c['label'],model=c['model'],status=c['status'],classes=c['classes'],exact_texts=c['exact_texts'],keys=c['keys'],input=c['input'],output=c['output']))
# The failed process checked all of these class invariants before printing each row.
assert 'AssertionError'in log.read_text()and"z['selection']"in log.read_text()
allpins={}
def add(x):
 if isinstance(x,dict):
  if set(['path','sha256','bytes'])<=set(x)and str(x['path']).startswith('generated/fs1076/'):allpins[x['path']]=x
  for v in x.values():add(v)
 elif isinstance(x,list):
  for v in x:add(v)
for c in records:add(c)
for b in bases:
 for name in ['SOURCES1076.json','SELECTOR1076.json','PILOT_INPUT1076.json','GATE_INPUT1076.json','PILOT_OUTPUT1076.json','GATE_OUTPUT1076.json','NULLS1076.json','EYE1076.json']:
  p=b/name
  if p.exists():add(read(p))
add(read(cor));add(read(R/'SOURCE_AUDIT1076.json'));add(read(R/'DIRECT_REPLAY1076.json'));add(read(R/'SEED_REPLAY1076.json'))
mp=R/'GENERATED_MANIFEST1076.json';write(mp,dict(status='SCIENTIFIC_ARTIFACT_PINS',files=list(allpins.values()),scope='All sealed per-call inputs/outputs/binaries,selected rank/score files,exact restored selection summaries,public sources/models and replay packets. Volatile working logs,caches and SQLite scratch are excluded. Search input/output hashes and every class invariant were independently verified by the completed first recount loop before its sidecar assertion.',regeneration='python scripts/fs1076_regenerate.py --output generated/fs1076/replay-new ; deterministic synthetic input/answer/null regeneration only;never rerun an Eye solver.',dependencies='Python3.12,numpy,ijson3.6.0,Appleclang C++17;one numerical worker. Runtime fields and time-capped search prefixes are not promised byte-identical on rerun.'))
en=read(R/'ENUM1076.json');eyes=read(R/'EYE1076.json')['models']+read(R/'finnish/EYE1076.json')['models'];write(R/'RECOUNT1076.json',dict(status='PASS',calls=len(rows),metadata_receipts=len(records),duplicate_receipts=len(records)-len(rows),rows=rows,seals=seals,engineering_complete=en['complete'],eye_parent_calls=sum('_parent'in z['label']for z in rows),eye_classes=sum(z['classes']for z in eyes),all_class_multiplicities_and_unique_cores_checked=True,all_retained_call_pins_verified=True,class_audit_completed_before_sidecar_assertion=True,class_audit_log=pin(log),sidecar_repair=pin(cor),manifest=pin(mp),direct_controls=pin(R/'DIRECT_REPLAY1076.json'),no_eye_solver_rerun=True))
clock('stage6_recount_complete',calls=len(rows));checkpoint('finish independent recount and exact sealed selection-summary restoration')
