"""Closeout replays. Never open or hash the Eye subtree in this stage."""
from sd1151_sourcesat import *
from sd1151_reference import reference,verify
from sd1151_nulls import strict_null
from sd1151_free import free_local

def same(a,b):return json.dumps(a,sort_keys=True)==json.dumps(b,sort_keys=True)
@lru_cache(None)
def source_book(name,bid):
 text=(G/f'books/PG{bid}.txt').read_text()[:BOOK_CHARS]
 return M97['tokenize'](name,text) if name.startswith('N_') else [ABC.index(c) for c in text]
def physical(z):
 assert encode(z['name'],z['key'],z['plaintext'])==z['ciphertext']
 assert reference(z['name'],z['key'],z['plaintext'])==z['ciphertext']

def source(z):
 name=z['name'];pt=z['plaintext'];classes,neq=union_geometry();v={}
 for cc,row in zip(classes,pt):
  for r,a in zip(cc,row):
   assert r not in v or v[r]==a
   v[r]=a
 assert all(v[a]!=v[b] for a,b in neq)
 ids=sorted({x['book'] for x in z.get('windows',[])})
 assert validate_source(name,pt,z['grammar'],ids)
 if z['grammar']=='G_NAT':
  rebuilt=[[None]*n for n in L]
  for w in z['windows']:
   word=source_book(name,w['book'])
   word=word[w['offset']:w['offset']+w['length']]
   rebuilt[w['body']][w['start']:w['start']+w['length']]=word
  assert rebuilt==pt
 physical(z)

def main():
 clock('stage6_replays_before');training();rows=[];seedkeys=0;nulls=0;windows_count=0
 for p in sorted((G/'witnesses').rglob('*.json')):
  z=read(p)
  if not all(k in z for k in ('name','key','plaintext','ciphertext')):continue
  verify(z)
  if z.get('grammar') in ('G_FREE','G_NAT'):
   source(z);windows_count+=len(z.get('windows',[]))
  rows.append(dict(artifact=pin(p),kind='SOURCE_WITNESS',physical=True))
 for p in sorted((G/'candidates').glob('*.json')):
  z=read(p)
  if all(k in z for k in ('name','key','plaintext','ciphertext')):
   physical(z);rows.append(dict(artifact=pin(p),kind='DEVELOPMENT_CANDIDATE_PHYSICAL_ONLY',physical=True))
 for p in sorted((G/'answers').glob('*.json')):
  z=read(p);assert same(draw(z['name'],z['seed']),z['key']);seedkeys+=1
  if 'plaintext' in z:
   source(z);windows_count+=len(z['windows']);ip=G/'inputs'/p.name;assert read(ip)['ciphertext']==z['ciphertext']
   rows.append(dict(artifact=pin(p),kind='FRESH_PLANT_KEY_AND_WINDOWS',physical=True,seed=z['seed']))
  else:rows.append(dict(artifact=pin(p),kind='HELD_KEY_DRAW_ONLY',seed=z['seed']))
 for p in sorted((G/'outputs').glob('*.json')):
  z=read(p)
  if z['status']=='SAT':
   ip=read(G/'inputs'/p.name);physical(z|dict(name=ip['name'],ciphertext=ip['ciphertext']));rows.append(dict(artifact=pin(p),kind='RETURNED_PILOT_OR_GATE_KEY',physical=True))
 for sealpath in R.glob('*_INPUT_SEAL1151.json'):
  if sealpath.name=='EYE_INPUT_SEAL1151.json':continue
  d=read(sealpath)
  for x in d.get('files',[])+d.get('truth_files_sealed',[]):assert pin(ROOT/x['path'])==x
  if 'null_seeds' not in d:continue
  parent=read(ROOT/d['files'][0]['path'])['ciphertext']
  for seed,x in zip(d['null_seeds'],d['files'][len(d['seeds']):]):
   ct,cert=strict_null(parent,seed);assert ct==read(ROOT/x['path'])['ciphertext'];nulls+=1
 for sealpath in R.glob('*_OUTPUT_SEAL1151.json'):
  for x in read(sealpath)['files']:assert pin(ROOT/x['path'])==x
 local=[]
 for r in read(R/'SOURCE_REPLAYABLE_WITNESSES1151.json')['rows']:
  p=G/f"replay/{r['id']}_G_FREE.json";q=free_local(r['id'],seconds=60,seed=r['seed'],node_cap=r['nodes'],outfile=p)
  assert q['verdict']=='WITNESS';assert pin(p)['sha256']==r['artifact']['sha256'];local.append(dict(id=r['id'],nodes=q['nodes'],sha256=pin(p)['sha256']))
 # Regenerate synthetic calibration inputs from public seeds, without opening
 # cached calibration outputs or any cached/raw Eye bytes.
 from sd1151_eye import random_packet
 random_replays=0
 for r in read(R/'RANDOM_BANDS1151.json')['rows']:
  for q in r['rows']:
   ct=random_packet(q['seed'],q['kind']!='iid');sha=hashlib.sha256(json.dumps(ct,separators=(',',':')).encode()).hexdigest();assert sha==q['input_sha256'];random_replays+=1
 preserved=[];changed=[]
 for x in read(R/'PINS1151.json')['files']:
  path=x['path'];p=G/'pinned'/path
  if p.exists():
   current=pin(p);assert current['sha256']==x['sha256'] and current['bytes']==x['bytes'];preserved.append(path)
 # Preserve the frozen source-contract files even if another lane has since
 # revised the live closeout. Live files are read only at these exact paths.
 for rel in ('scripts/m97_1149_models.py','results/marathon97_1149_20261106/KILL_TABLE1149.json','results/marathon97_1149_20261106/STAGE_DISPOSITION1149.json','notes/MARATHON97_20261106.md'):
  frozen=G/'pinned'/rel;live=ROOT/rel
  if frozen.exists() and live.exists():
   fs=pin(frozen);ls=pin(live)
   if fs['sha256']!=ls['sha256']:changed.append(dict(path=rel,pinned_sha256=fs['sha256'],live_sha256=ls['sha256']))
 write(R/'REPLAY1151.json',dict(status='PASS',artifacts=rows,source_windows_reconstructed=windows_count,held_uniform_keys_seed_replayed=seedkeys,synthetic_strict_nulls_seed_replayed=nulls,deterministic_free_witnesses=local,calibration_input_seed_replays=random_replays,Eye_null_replay_receipt=pin(R/'EYE_NULL_SEED_REPLAY1151.json'),Eye_reencryption='All complete Eye/random outputs were independently re-encrypted inside Stage5. Stage6 reuses those sealed receipts and never opens or hashes that subtree.',pinned_files_preserved=len(preserved),live_1149_closeout_differences=changed,qualification='Every complete returned source, candidate, pilot and gate key is independently re-encrypted. Failed candidates receive physical-only credit. Capped trajectories and early elapsed-temperature prototypes are not claimed bitwise reproducible. Fresh key draws, stored natural windows, strict nulls, five selected node-temperature free witnesses and all calibration input seeds are replayed.'))
 clock('stage6_replays_complete',physical_packets=len(rows),random_seed_replays=random_replays)

if __name__=='__main__':main()
