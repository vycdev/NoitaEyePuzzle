import json, hashlib, csv, collections, pathlib, datetime
base=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/sparse_delay_chart_20261029')
out=pathlib.Path('results/sparse_chart_saved_lag_census_20261029')
def read(p): return json.loads(p.read_text())
def pin(p, r):
 b=p.read_bytes(); assert len(b)==r['bytes'] and hashlib.sha256(b).hexdigest()==r['sha256'], str(p)
manifest={x['path']:x for x in read(base/'GENERATED_MANIFEST.json')['files']}
rows=[]; summary={}
for stage in ('development','screen','calibration','pilot'):
 seal=read(base/(stage.upper()+'_CLOSED_SEAL.json')); assert seal['status']=='CLOSED BEFORE AGGREGATION'
 for f in seal['files']: pin(pathlib.Path(f['path']), f)
 jobpath=base/'generated'/f'{stage}_jobs.json'; pin(jobpath,manifest[str(jobpath)])
 jobs=read(jobpath); packets=base/'generated'/f'{stage}_packets.jsonl'
 with packets.open() as src:
  ps=[json.loads(line) for line in src]
 assert len(jobs)==len(ps)=={'development':96,'screen':48,'calibration':96,'pilot':96}[stage]
 for j,p in zip(jobs,ps):
  assert all(j[k]==p[k] for k in ('stage','id','trial','control'))
  rows.append(dict(stage=stage,trial=p['trial'],arm=p['id'],language=p['language'],book=p['book']['id'],book_start=p['book']['start'],source_hash=p['source_hash'],key_hash=p['key_hash'],base_key_hash=p['base_key_hash']))
 groups=collections.defaultdict(list)
 for r in rows:
  if r['stage']==stage: groups[r['trial']].append(r)
 for g in groups.values():
  assert len({r['arm'] for r in g})==len(g)
  assert len({r['source_hash'] for r in g})==1
 summary[stage]={'packets':len(ps),'groups':len(groups),'arms':dict(collections.Counter(x['id'] for x in jobs)),'paired_triples':sum({'TB3','K1W8','K2W8'}<=set(x['arm'] for x in g) for g in groups.values()),'source_hash_per_group':True,'base_key_hash_counts':dict(collections.Counter(len({r['base_key_hash'] for r in g}) for g in groups.values()))}
with (out/'INVENTORY.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader();w.writerows(rows)
(out/'INVENTORY.json').write_text(json.dumps(summary,indent=2)+'\n')
print(json.dumps(summary,indent=2))
