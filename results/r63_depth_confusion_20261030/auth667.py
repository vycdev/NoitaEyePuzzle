import collections, hashlib, json, pathlib, time
D=pathlib.Path(__file__).resolve().parent
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main')
F=json.loads((D/'FREEZE.json').read_text()); arms=F['arms']; fields=F['features']
pins={'jobs.json':'41460605163a742cfc0a44a9535f7e8f1b24944d1819b2c2fc399b00301c6faa','packets.jsonl':'69f75e690ac90032535143348b8249e1b7c9b269d57b0b1d6b10e1bdce865b93','rows.jsonl':'851419cf9a681559d960697e6df3bdc6e37f0f18437820916dcb2e1d7998f033'}
def lines(p):
 with p.open() as f:
  for l in f: yield json.loads(l)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
info={k:{'bytes':(P/k).stat().st_size,'sha256':sha(P/k)} for k in pins}
assert all(info[k]['sha256']==v for k,v in pins.items())
jobs=json.loads((P/'jobs.json').read_text());rows=list(lines(P/'rows.jsonl'));by={}; alloc=collections.Counter(); corner=collections.Counter();langs=collections.Counter();books=collections.Counter();missing=collections.Counter();inf=collections.Counter()
for r in rows:
 k=(r['id'],r['trial']);assert k not in by and r['id'] in arms and r['language'] in ('en','fi') and r['book']['language']==r['language'];by[k]=r;alloc[r['id']]+=1;langs[r['id'],r['language']]+=1;books[r['id'],r['language'],str(r['book']['id'])]+=1;corner[r['id'],r['language']]+=bool(r['group_corner'])
 for x in fields:
  v=r[x];assert v is None or v=='INF' or (type(v) in (int,float) and __import__('math').isfinite(v));missing[x]+=v is None;inf[x]+=v=='INF'
assert [alloc[a] for a in arms]==F['allocations']; assert len(jobs)==sum(F['allocations'])-alloc['R_6_3_NULL']
seen=set();shared={}; packet_n=0
for p in lines(P/'packets.jsonl'):
 k=(p['id'],p['trial']); assert k in by and k not in seen;seen.add(k);r=by[k];assert p['language']==r['language'] and p['book']==r['book']; t=p['trial']; source=(p['source_hash'],p['language'],p['book']['id'],p['book']['start']);assert t not in shared or shared[t]==source;shared[t]=source;packet_n+=1
assert len(seen)==len(rows)
obj={'input_pins':info,'allocations':dict(alloc),'language':{str(k):v for k,v in sorted(langs.items())},'corners':{str(k):v for k,v in sorted(corner.items())},'books':{str(k):v for k,v in sorted(books.items())},'feature_missing':dict(missing),'feature_INF':dict(inf),'distinct_source_trials':len(shared),'packets':packet_n,'checks':'PASS: unique arm/trial, packet-row identity, paired source hash and book provenance, allocation, all 16 field serialization'}
(D/'AUTHENTICATION.json').write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
print('PASS',packet_n,dict(corner))
