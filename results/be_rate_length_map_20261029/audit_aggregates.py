import json,collections,statistics,math,pathlib
D=pathlib.Path(__file__).parent
rows=[json.loads(x) for x in open(D/'generated/main.jsonl')];baseline={r['trial']:r for r in rows if r['id']=='T0'};cells=[r for r in rows if r['id']=='cell'];got=json.load(open(D/'AGGREGATES.json'))
def dist(vals):
 a=sorted(x for x in vals if x is not None);n=len(a)
 return {'n':n,'missing':0,'median':statistics.median(a) if n else None,'central95':[a[(n+39)//40-1],a[(39*n+39)//40-1]] if n else None}
def check(rr,g):
 assert g['n']==len(rr) and g['attempts']==sum(x['attempts'] for x in rr) and g['rejections']==sum(x['attempts']-1 for x in rr)
 for name,vals in [('realized_edits',[x['changed'] for x in rr]),('active_forks',[sum(e['active'] for e in x['edits']) for x in rr])]:
  z=dist(vals);z['missing']=32-len(vals);assert g[name]==z
 for name in ('b','C6','S2','E8'):
  vals=[x['metrics'][name] for x in rr];d=[]
  for x,v in zip(rr,vals):
   b=baseline[x['trial']]['metrics'][name];d.append(v-b if v is not None and b is not None else None)
  z=dist(vals);z['missing']=len(rr)-z['n'];dz=dist(d);dz['missing']=len(rr)-dz['n'];z['paired_delta']=dz;assert z==g[name]
checks=0
for k,v in got.items():
 p,L=map(float,k.split('/'));rr=[x for x in cells if x['p']==p and x['L']==L];check(rr,v['all']);checks+=1
 for typ in ('language','book'):
  for ident,summary in v[typ].items():
   sub=[x for x in rr if str(x['language'] if typ=='language' else x['book']['id'])==ident];check(sub,summary);checks+=1
(D/'AGGREGATION_AUDIT.json').write_text(json.dumps({'independent_stratum_checks':checks,'fields':'all distributions, paired differences, attempts and edits','pass':True},indent=2)+'\n')
