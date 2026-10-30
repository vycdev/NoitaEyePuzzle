import json,time,datetime
from pathlib import Path
from consumer700 import report,markdown,uncertainty
P=Path('results/dp24_prototype_leverage_20261030');rows=json.loads((P/'generated/control_allocation.json').read_text())['balanced'];t=time.monotonic();r=report(rows);m=markdown(r);a=time.monotonic()-t;t=time.monotonic();u=uncertainty(rows);b=time.monotonic()-t
assert r['pooled']['paired']['DP24-K0']['counts']==[984,8,32,0] and u['draws']==2000 and '| pooled | 1024 |' in m
(P/'TIMING_SYNTHETIC.json').write_text(json.dumps({'status':'PASS','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'full_consumer_seconds':a,'uncertainty_seconds':b,'blocks':1024,'draws':2000},indent=2)+'\n');print('PASS',a,b)
