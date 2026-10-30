import json,hashlib,collections,pathlib,time,datetime,itertools,math
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/r63_held_out_card_20261030/generated/main')
F=json.loads((D/'FREEZE.json').read_text()); m=json.loads((G/'manifest644.json').read_text()); start=time.monotonic()
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def lines(p):
 with p.open() as f:
  for x in f:yield json.loads(x)
pins={}
for name in ('jobs.json','rows.jsonl','packets.jsonl'):
 entry=next(e for e in m['files'] if e['path'].endswith('/main/'+name)); p=P/name
 pins[name]={'bytes':p.stat().st_size,'sha256':digest(p)}
 assert all(pins[name][k]==entry[k] for k in ('bytes','sha256'))
rows={}; alloc=collections.Counter(); corners=collections.Counter(); missing=collections.Counter(); inf=collections.Counter()
for r in lines(P/'rows.jsonl'):
 k=(r['id'],r['trial']); assert k not in rows and r['id'] in F['arms']; rows[k]=r; alloc[r['id']]+=1
 for f in F['features']:
  v=r[f]; assert v is None or v=='INF' or (type(v) in (int,float) and math.isfinite(v));missing[f]+=v is None;inf[f]+=v=='INF'
assert [alloc[a] for a in F['arms']]==F['allocations']
seen=set(); sources={}; flags={};books=collections.Counter()
for p in lines(P/'packets.jsonl'):
 k=(p['id'],p['trial']);assert k in rows and k not in seen; seen.add(k);r=rows[k]; assert (p['language'],p['book'])==(r['language'],r['book']); src=(p['source_hash'],p['language'],p['book']['id'],p['book']['start']); assert p['trial'] not in sources or sources[p['trial']]==src;sources[p['trial']]=src
 books[p['language'],str(p['book']['id'])]+=1
 counts=[0]*64; opp=[0]*64
 for a,b in itertools.combinations(p['S'],2):
  d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
  if not d or d==min(len(a),len(b)):continue
  for i in range(64):
   j=d+i+1
   if j<min(len(a),len(b)):opp[i]+=1; counts[i]+=a[j]==b[j]
 assert counts==r['lag_counts'] and opp==r['opportunities']
 floor=all(r[x]>=n for x,n in [('passages',18),('extras',13),('closures',69),('noncommuting',119),('triangle_agreements',25)]) and r['closure_status']!='UNKNOWN' and not r['triangle_failures']
 corner=floor and 45<=sum(counts[:32])<=95 and sum(counts[:4])*144<=6*sum(opp[:4]) and sum(counts[4:8])*144>=8*sum(opp[4:8])
 assert corner==r['group_corner'];flags[str(k[0])+'|'+str(k[1])]=corner;corners[k[0],r['language']]+=corner
assert len(seen)==len(rows)==16384 and len(sources)==4096
(G/'corners.json').write_text(json.dumps(flags,sort_keys=True)+'\n')
out={'status':'PASS','input_pins':pins,'allocations':dict(alloc),'corner_counts':{str(k):v for k,v in sorted(corners.items())},'source_trials':len(sources),'packets':len(seen),'books':{str(k):v for k,v in sorted(books.items())},'missing':dict(missing),'inf':dict(inf),'scope':'own lag arrays on every packet; predicate recomputed from saved graph floors, which are not independently discovered here','seconds':time.monotonic()-start,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'AUTH.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print('PASS',out['seconds'],flush=True)
