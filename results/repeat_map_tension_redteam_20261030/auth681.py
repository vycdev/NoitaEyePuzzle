#!/usr/bin/env python3
"""Authenticate named archived inputs, without accessing target arrays."""
import collections, datetime, hashlib, json, pathlib, subprocess
ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
D=pathlib.Path(__file__).resolve().parent
BASE=ROOT/'results/repeat_map_delay_tension_20261030'
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def load(p):return json.loads(p.read_text())
def save(name,x):(D/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def record(stage):
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'awake_start':'2026-10-30T11:33:05Z'})+'\n')
record('authentication_before')
manifest=load(BASE/'GENERATED_MANIFEST.json'); ent={v['path']:v for v in manifest['files']}; receipts=[]
for f in ('jobs.json','packets.jsonl','rows.jsonl'):
 p=BASE/'generated/main'/f; rel=str(p.relative_to(ROOT)); want=ent[rel];actual=digest(p);assert p.stat().st_size==want['bytes'] and actual==want['sha256'],rel
 receipts.append({'path':str(p),'bytes':p.stat().st_size,'sha256':actual,'manifest':str(BASE/'GENERATED_MANIFEST.json')})
closure=[]
for v in load(BASE/'AUTHENTICATION.json')['files']:
 p=ROOT/v['path']; assert p.is_file(),p
 actual=digest(p);assert actual==v['sha256'] and p.stat().st_size==v['bytes'],p
 closure.append({'path':str(p),'bytes':p.stat().st_size,'sha256':actual})
for name in ('worker661.cjs','detector661.cjs','PROTOCOL_661.json','TARGET_RECOUNT.json'):
 p=BASE/name;rel=str(p.relative_to(ROOT)); raw=subprocess.check_output(['git','show','99caea60:'+rel],cwd=D); actual=digest(p);assert hashlib.sha256(raw).hexdigest()==actual,(p,actual)
 receipts.append({'path':str(p),'bytes':p.stat().st_size,'sha256':actual,'commit':'99caea60'})
jobs=load(BASE/'generated/main/jobs.json');jkeys=[(x['id'],x['trial']) for x in jobs];assert len(jkeys)==len(set(jkeys))==45056
arms=collections.Counter(a for a,t in jkeys);assert arms=={'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096}
assert len({t for a,t in jkeys})==16384
# Both files are matched by identity, not storage order; source/provenance checked per block.
keys=set(jkeys); rows={}; books=collections.Counter(); langs=collections.Counter()
with (BASE/'generated/main/rows.jsonl').open() as f:
 for line in f:
  r=json.loads(line);key=(r['id'],r['trial']);assert key in keys and key not in rows
  rows[key]=(r['language'],r['book']);books[(r['language'],str(r['book']['id']))]+=1;langs[(r['id'],r['language'])]+=1
assert len(rows)==len(keys)
provenance={};seen=set(); count=0
with (BASE/'generated/main/packets.jsonl').open() as f:
 for line in f:
  p=json.loads(line);key=(p['id'],p['trial']);assert key in keys and key not in seen;seen.add(key);count+=1
  assert (p['language'],p['book'])==rows[key]
  item=(p['language'],p['book'],p['pt'],p['source_hash'])
  if p['trial'] in provenance:assert provenance[p['trial']]==item
  else:provenance[p['trial']]=item
assert len(seen)==len(keys)
save('INPUTS.json',{'status':'PASS','main':receipts,'authenticated_644_632_closure':closure,'closure_count':len(closure),'counts':dict(arms),'distinct_trials':len(provenance),'language_allocations':{f'{a}/{l}':v for (a,l),v in langs.items()},'carrier_book_counts':{f'{l}/{b}':n for (l,b),n in books.items()},'pairing':'(arm, trial); packet language, book, plaintext and source digest checked within trial','permitted_target':'committed TARGET_RECOUNT.json point only','excluded':'step 680, all active results, raw Eye arrays and hashes, private fixture and historical answers','shared_methods':'canonical passage discovery and source/key factory are shared; no producer scientific reducer imported'})
record('authentication_checkpoint')
print('PASS',len(closure),count,len(provenance),flush=True)
