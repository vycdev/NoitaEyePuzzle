#!/Users/vycdev/eyeloop/venv/bin/python
"""Read-only authentication of the three named saved 644 roles."""
import collections, hashlib, json, pathlib, time
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030')
out=pathlib.Path('results/saved_return_lag_parity_20261030')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''): h.update(b)
 return h.hexdigest()
manifest=json.loads((root/'GENERATED_MANIFEST.json').read_text())
pins={}
for name in ('jobs.json','packets.jsonl','rows.jsonl'):
 p=root/'generated/main'/name
 m=next(x for x in manifest['files'] if x['path'].endswith('/main/'+name))
 pins[name]={'sha256':digest(p),'bytes':p.stat().st_size,'manifest_sha256':m['sha256'],'match':digest(p)==m['sha256'] and p.stat().st_size==m['bytes']}
assert all(p['match'] for p in pins.values())
jobs=json.loads((root/'generated/main/jobs.json').read_text())
ids={'K0','R_6_3','R_6_3_NULL'}
packets={}; rows={}; duplicate=[]
for filename,store in [('packets.jsonl',packets),('rows.jsonl',rows)]:
 with (root/'generated/main'/filename).open() as f:
  for line in f:
   x=json.loads(line)
   if x['id'] not in ids: continue
   k=(x['trial'],x['id'])
   if k in store: duplicate.append((filename,k))
   store[k]=x
assert not duplicate
assert len(packets)==len(rows)==12288 and set(packets)==set(rows)
trials=sorted({k[0] for k in packets}); assert len(trials)==4096
jobset={(x['trial'],x['id']) for x in jobs}
assert all((t,'K0') in jobset and (t,'R_6_3') in jobset for t in trials)
books=collections.Counter(); lengths=collections.Counter(); errors=[]
for t in trials:
 p=[packets[t,i] for i in ('K0','R_6_3','R_6_3_NULL')]
 r=[rows[t,i] for i in ('K0','R_6_3','R_6_3_NULL')]
 if len({x['source_hash'] for x in p})!=1 or len({json.dumps(x['book'],sort_keys=True) for x in p})!=1 or len({x['language'] for x in p})!=1 or p[2].get('parent_id')!='R_6_3': errors.append(t)
 for x,y in zip(p,r):
  if x['trial']!=y['trial'] or x['id']!=y['id'] or x['language']!=y['language'] or x['book']!=y['book'] or len(x['S'])!=9: errors.append((t,x['id']))
  lengths[tuple(map(len,x['S']))]+=1
 books[(p[0]['language'],p[0]['book']['id'])]+=1
assert not errors, errors[:3]
receipt={'input_pins':pins,'roles':{i:sum(k[1]==i for k in packets) for i in ids},'distinct_blocks':len(trials),'duplicates':duplicate,'join_errors':errors,'book_counts':{str(k):v for k,v in sorted(books.items())},'ciphertext_length_vectors':{str(k):v for k,v in lengths.items()},'scope':'Identity, metadata and parent/source-hash agreement only; source/key hashes not independently recomputed, physical checks not performed.'}
(out/'PRECHECK.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n')
print(json.dumps(receipt,indent=2,sort_keys=True))
