import json,datetime
from pathlib import Path
from consumer700 import report,markdown
P=Path('results/dp24_prototype_leverage_20261030');rows=[]
for i in range(1024):
 en=i<900;d=int(not en);k=int(en and i<180)
 rows.append({'block':i,'language':'en' if en else 'fi','replica':i%4,'book':i%9,'DP24':d,'K0':k,'DP24_NULL':None if i==0 else 0,'DICE24':d})
rows=json.loads(json.dumps(rows));(P/'generated/confounded_control.json').write_text(json.dumps(rows,separators=(',',':'))+'\n');r=report(rows);x=r['pooled']['paired']['DP24-K0']
assert x['counts']==[720,180,124,0] and x['difference']==-56/1024 and r['pooled']['standardized_50_50']['DP24-K0']==.4
assert r['strata']['fi']['paired']['DP24-K0']['difference']==1 and r['strata']['en']['paired']['DP24-K0']['difference']==-.2
z=r['pooled']['paired']['DP24-DP24_NULL'];assert z['missing']==1 and z['n']==1023 and z['allocated']==1024 and z['bounds']==[123/1024,124/1024]
s=markdown(r);assert '| pooled | 1024 | 720 | 180 | 124 | 0 |' in s
(P/'ALLOCATION_CONTROL.json').write_text(json.dumps({'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'pooled_counts':x['counts'],'pooled_difference':x['difference'],'standardized_difference':.4,'missing_null_pair':z,'json_and_markdown':'PASS'},indent=2)+'\n');print('PASS',x['counts'])
