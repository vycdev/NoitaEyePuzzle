#!/Users/vycdev/eyeloop/venv/bin/python
import json,math,copy,hashlib
from pathlib import Path
from instrument522 import tables,needed,bound
P=Path(__file__).resolve().parent
def valid(x):
 assert len(x['rows'])==8
 assert [r['language'] for r in x['rows']]==['en']*4+['fi']*4
 for i,r in enumerate(x['rows']):
  assert r['group']==i and 0<=r['hits']<=144 and r['Z']==r['hits']/144
 mean=sum(r['Z'] for r in x['rows'])/8
 assert x['mean']==mean and x['gap']==mean-4/144
 assert x['tables']==tables(x['gap']) and x['n']==needed(x['gap'])
 assert x['report']==f"mean={mean:.12f}; gap={x['gap']:.12f}; n={x['n']}"
def seal(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
rows=[{'group':i,'language':'en' if i<4 else 'fi','hits':i+10,'Z':(i+10)/144} for i in range(8)]
m=sum(r['Z'] for r in rows)/8;g=m-4/144
x={'rows':rows,'mean':m,'gap':g,'tables':tables(g),'n':needed(g),'report':f'mean={m:.12f}; gap={g:.12f}; n={needed(g)}'}
p=P/'generated'/'fixture.json';p.write_text(json.dumps(x));valid(json.loads(p.read_text()))
mut=[]
for name in ['row','mean','n','stratum','report','table']:
 y=copy.deepcopy(x)
 if name=='row': y['rows'][0]['hits']+=1
 if name=='mean': y['mean']+=.01
 if name=='n': y['n']+=2
 if name=='stratum': y['rows'][0]['language']='fi'
 if name=='report': y['report']=y['report'].replace('mean=','mean=0')
 if name=='table': y['tables']['gaps'][0]['at_n'][0]=0
 digest=seal(y)
 try:valid(y)
 except AssertionError: mut.append({'mutation':name,'rehashed_sha256':digest,'semantic_consumer':'REJECTED'})
 else:raise RuntimeError(name)
assert len(mut)==6
(P/'SEMANTIC_TEST.json').write_text(json.dumps({'status':'PASS','mutations':mut,'control':'serialized input round trip, recomputed row, strata, mean, gap, n, table and numerical prose'},indent=2)+'\n')
