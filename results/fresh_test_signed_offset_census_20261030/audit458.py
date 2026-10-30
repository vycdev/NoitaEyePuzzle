#!/usr/bin/env python3
"""Post-seal empty reconstruction: independently check maps, sets and tables."""
import collections, hashlib, itertools, json
from pathlib import Path
R=Path(__file__).resolve().parent;G=R/'generated';SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/discriminator_ceiling_v3_20261029/generated')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
load=lambda p:json.loads(p.read_text())
seal=load(R/'SEAL.json');assert sha(G/'sealed_results.jsonl')==seal['results_sha256']
jobs=load(SRC/'test_jobs.json');families=('K0','LF4','LF3','TB3','FA16','SR12','TB3-S90'); expected={(x['id'],x['trial']) for x in jobs if x['id'] in families};assert len(expected)==448
assert sha(SRC/'test_packets.jsonl')==seal['carrier_sha256']
projection=[];schemas=collections.Counter()
with (SRC/'test_packets.jsonl').open() as inp:
 for line in inp:
  x=json.loads(line);k=(x['id'],x['trial'])
  if k in expected:
   schemas[tuple(sorted(x))]+=1;projection.append({a:x[a] for a in ('id','trial','language','S','H')})
projection.sort(key=lambda x:(x['id'],x['trial'])); assert len(projection)==len(expected)==len({(x['id'],x['trial']) for x in projection})
reconstructed=[]; passages=0
for r in projection:
 S=r['S'];sets={f'{i},{j}':set() for i,j in itertools.combinations(range(len(S)),2)}
 for h in r['H']:
  i,j,s,e,t,u=[h[k] for k in ('i','j','start','end','other_start','other_end')]; assert 0<=i<j<len(S) and 0<=s<e<=len(S[i]) and 0<=t<u<=len(S[j]) and e-s==u-t
  pairs=list(zip(S[i][s:e],S[j][t:u]));fwd=dict(pairs);rev={b:a for a,b in pairs};assert all(fwd[a]==b and rev[b]==a for a,b in pairs)
  assert len(pairs)>=24 and len(pairs)-len(fwd)>=3 and 4*sum(a==b for a,b in pairs)<=len(pairs)
  assert h['offset']==t-s and h['length']==e-s and sorted(map(list,fwd.items()))==sorted(h['arrows'])
  # Reverse edge, then map it back to fixed body order.
  sets[f'{i},{j}'].add(-(s-t));passages+=1
 pairs={k:sorted(v) for k,v in sets.items()};n=max(map(len,pairs.values()),default=0)
 reconstructed.append({'id':r['id'],'trial':r['trial'],'language':r['language'],'pairs':pairs,'max':n,'witnesses':[k for k,v in pairs.items() if len(v)==n],'floors':{str(q):n>=q for q in (3,4,5)}})
sealed=[json.loads(l) for l in (G/'sealed_results.jsonl').read_text().splitlines()];assert reconstructed==sealed
T=load(R/'TABLES.json')
for fam in families:
 for lang in ('en','fi','pooled'):
  group=[x for x in reconstructed if x['id']==fam and (lang=='pooled' or x['language']==lang)];v=T[fam+'/'+lang];n=len(group);assert v['n']==n
  assert v['hist']=={str(k):v for k,v in sorted(collections.Counter(x['max'] for x in group).items())}
  for q in (3,4,5):assert v['floors'][str(q)]==sum(x['max']>=q for x in group)
  assert v['lost_3_to_4']==sorted(x['trial'] for x in group if x['max']==3)
  assert v['lost_4_to_5']==sorted(x['trial'] for x in group if x['max']==4)
lines=['| Family / language | n | cardinality histogram | ≥3 | ≥4 | ≥5 |','|---|---:|---|---:|---:|---:|']
for fam in families:
 for lang in ('en','fi','pooled'):
  k=fam+'/'+lang;v=T[k];n=v['n'];fmt=lambda x:f'{x}/{n} ({100*x/n:.1f}%)' if n else 'undefined (0)'
  lines.append(f"| {k} | {n} | {json.dumps(v['hist'],sort_keys=True)} | {fmt(v['floors']['3'])} | {fmt(v['floors']['4'])} | {fmt(v['floors']['5'])} |")
assert '\n'.join(lines)+'\n'==(R/'TABLES.md').read_text()
# An empty destination is re-exported from the pinned carrier; no producer score fields are copied.
p=G/'empty_rebuild';p.mkdir(exist_ok=True)
with (p/'projection.jsonl').open('w') as o:
 for r in projection:o.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
assert sha(p/'projection.jsonl')==seal['projection_sha256']
(p/'tables.md').write_text('\n'.join(lines)+'\n')
receipt={'groups':len(reconstructed),'passages_validated':passages,'independent_reconstruction_equal':True,'empty_projection_sha256':sha(p/'projection.jsonl'),'report_equal':True,'carrier_schemas':[{'keys':list(k),'count':v} for k,v in schemas.items()],'saved_max_offset_field':'absent in selected packet top-level schemas; no score or classifier files read'}
(R/'REBUILD.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,indent=2))
