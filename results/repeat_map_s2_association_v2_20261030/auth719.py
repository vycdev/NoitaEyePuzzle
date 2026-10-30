import json, hashlib, pathlib, collections, time, datetime
D=pathlib.Path(__file__).resolve().parent
src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def rows(p):
 with p.open() as f:
  for line in f: yield json.loads(line)
started=time.monotonic(); manifest=json.loads((src/'GENERATED_MANIFEST.json').read_text());wanted=['generated/main/jobs.json','generated/main/packets.jsonl','generated/main/rows.jsonl'];pins={}
for name in wanted:
 p=src/name; record=next(x for x in manifest['files'] if x['path'].endswith('/'+name)); actual=digest(p);assert p.stat().st_size==record['bytes'] and actual==record['sha256'];pins[name]={'bytes':p.stat().st_size,'sha256':actual}
jobs=json.loads((src/wanted[0]).read_text()); keys=[(p['trial'],p['id']) for p in jobs if p['id'] in ('K0','R_8_0')];assert len(keys)==len(set(keys))==20480
setkeys=set(keys);pack={};counts=collections.Counter();books=collections.Counter()
for p in rows(src/wanted[1]):
 if p['id'] not in ('K0','R_8_0'):continue
 k=(p['trial'],p['id']);assert k not in pack and k in setkeys
 pack[k]=(p['language'],p['book'],p['source_hash'],hashlib.sha256(json.dumps(p['pt'],separators=(',',':')).encode()).hexdigest());counts[p['id']]+=1;books[(p['id'],p['language'],p['book']['id'])]+=1
assert counts=={'K0':16384,'R_8_0':4096} and set(pack)==setkeys
common={t for t,a in keys if a=='R_8_0'};assert len(common)==4096
for t in common:assert (t,'K0') in pack and pack[t,'K0']==pack[t,'R_8_0']
seen=set()
for r in rows(src/wanted[2]):
 if r['id'] not in ('K0','R_8_0'):continue
 k=(r['trial'],r['id']);assert k not in seen and k in pack;seen.add(k);assert (r['language'],r['book'])==pack[k][:2]
assert seen==setkeys
out={'status':'PASS','files':pins,'population_counts':dict(counts),'paired_blocks':len(common),'paired_metadata_and_complete_plaintext_identity':True,'jobs_packets_rows_unique_and_equal':True,'book_counts':{'/'.join(map(str,k)):v for k,v in sorted(books.items())},'seconds':time.monotonic()-started,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'INPUTS.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
print(json.dumps(out))
