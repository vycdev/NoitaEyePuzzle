import json,sys,collections,math,statistics,pathlib
D=pathlib.Path(__file__).parent
R=[json.loads(s) for s in open(D/'generated/main.jsonl')];base={r['trial']:r for r in R if r['id']=='T0'}
cells=[r for r in R if r['id']=='cell'];assert len(cells)==512 and len(base)==32
assert len({(r['key_hash'],r['source_hash']) for r in base.values()})==32
for r in cells:
 if r['p']==0:assert r['S']==base[r['trial']]['S'] and r['pt']==base[r['trial']]['pt']
def dist(v):
 v=sorted(x for x in v if x is not None);n=len(v)
 return {'n':n,'missing':32-n,'median':statistics.median(v) if n else None,'central95':[v[math.ceil(.025*n)-1],v[math.ceil(.975*n)-1]] if n else None}
def metric(r,k):return r['metrics'][k]
def block(rr):
 out={'n':len(rr),'attempts':sum(r['attempts'] for r in rr),'rejections':sum(len(r['rejected']) for r in rr),'realized_edits':dist([r['changed'] for r in rr]),'active_forks':dist([sum(e['active'] for e in r['edits']) for r in rr])}
 for k in ('E8','S2','b','C6'):
  v=[metric(r,k) for r in rr];delta=[None if metric(r,k) is None or metric(base[r['trial']],k) is None else metric(r,k)-metric(base[r['trial']],k) for r in rr]
  out[k]=dist(v);out[k]['missing']=len(rr)-out[k]['n'];out[k]['paired_delta']=dist(delta);out[k]['paired_delta']['missing']=len(rr)-out[k]['paired_delta']['n']
 return out
out={}
for p in (0,.25,.5,1):
 for L in (1,3,6,12):
  rr=[r for r in cells if r['p']==p and r['L']==L];assert len(rr)==32
  s={'all':block(rr),'language':{},'book':{},'duplicate_p0':p==0}
  for field in ('language','book'):
   keys=sorted(set(str(r[field] if field=='language' else r['book']['id']) for r in rr))
   for k in keys:s[field][k]=block([r for r in rr if str(r[field] if field=='language' else r['book']['id'])==k])
  out[f'{p:g}/{L}']=s
# Second loop rebuilds grouping independently and verifies all aggregates, including every stratum.
groups=collections.defaultdict(list)
for r in cells:
 key=f"{r['p']:g}/{r['L']}";groups[(key,'all','')].append(r);groups[(key,'language',r['language'])].append(r);groups[(key,'book',str(r['book']['id']))].append(r)
for (key,kind,sub),rr in groups.items():
 got=out[key]['all'] if kind=='all' else out[key][kind][sub];assert got==block(rr)
 for k in ('E8','S2','b','C6'):
  vals=sorted(r['metrics'][k] for r in rr if r['metrics'][k] is not None);assert got[k]['n']==len(vals)
  if vals:assert got[k]['median']==statistics.median(vals) and got[k]['central95']==[vals[(len(vals)+39)//40-1],vals[(39*len(vals)+39)//40-1]]
(D/'AGGREGATES.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
