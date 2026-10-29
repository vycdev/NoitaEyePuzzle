import json,hashlib,collections,datetime
from pathlib import Path
from step204_books import load
P=Path(__file__).resolve().parent;G=P/'generated';books=load()
prefix=[24,24,24,5,9,5,20,20,20]
# Take the historical opening tree from the already-authenticated source module's constant, as encoded in the saved packets.
rows=list(map(json.loads,(G/'main_trace.jsonl').open())); expected=None; attempts=0
for d in rows:
 z=d['packet'];p=d['provenance'];text,alphabet=books[p['book']['id']]; state=[[None]*len(x) for x in z['pt']]
 for n in p['nodes']:
  if n['type']=='BE3_source':break
  if 'body' in n:state[n['body']][n['pos']]=n['value']
 assert all(all(v is not None for v in x) for x in state)
 def tree(pt):
  out=[]
  for i,a in enumerate(pt):
   for b in pt[i+1:]:
    k=0
    while k<min(len(a),len(b)) and a[k]==b[k]:k+=1
    out.append(k)
  return out
 if expected is None:expected=tree(z['pt'])
 for plan in p['plans']:
  temp=[x[:] for x in state]
  for e in plan['edits']:
   assert e['tokens']==[alphabet.index(c) for c in text[e['start']:e['start']+e['L']]]
   for b in e['members']:temp[b][e['at']:e['at']+e['L']]=e['tokens']
  assert (tree(temp)==expected)==plan['accepted']
  if plan['accepted']:assert temp==z['pt']
  attempts+=1
closure=json.loads(Path('results/ts_frame_complete_screen_20261029/ACTUAL_READ_CLOSURE.json').read_text());pin=[]
for e in closure['files']:
 q=Path(e['path']);s=str(q)
 selected=(s.endswith('.cjs') or (s.endswith('.txt') and s.startswith('/Users/vycdev/code/NoitaEyePuzzle/')) or s.endswith('/fingerprint_catalogue_20261029/PROTOCOL.json') or s.endswith('/selection_matched_families_20261028/PROTOCOL.json') or '/marathon13_20261029/' in s and (s.endswith('GENERATED_MANIFEST.json') or s.endswith('confirm_scores.jsonl') or s.endswith('confirm_packets.jsonl')))
 if selected:
  b=q.read_bytes();assert len(b)==e['bytes'] and hashlib.sha256(b).hexdigest()==e['sha256'],s;pin.append(s)
freeze=json.loads((P/'FREEZE.json').read_text())
for name,sha in freeze['hashes'].items():assert hashlib.sha256((P/name).read_bytes()).hexdigest()==sha
result={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS','main_packets':len(rows),'independent_BE3_plans':attempts,'source_closure_files_verified':len(pin),'files':pin,'frozen_code_and_ids_verified':len(freeze['hashes'])}
(P/'VALIDATION.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='files'}))
