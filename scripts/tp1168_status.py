"""Read only this task's receipts; no process inventory or original Eye access."""
from tp1168_common import *
now=dt.datetime.now(dt.timezone.utc);print(now.isoformat(),f'awake={(now-START).total_seconds()/60:.2f}min',f'remaining={(DEADLINE-now).total_seconds()/60:.2f}min')
for p in sorted((G/'outputs').glob('*.json.progress.json')):
    if Path(str(p).removesuffix('.progress.json')).exists():continue
    r=read(p);print(p.name.removesuffix('.json.progress.json'),dict(seconds=round(r.get('elapsed_seconds',0),1),nodes=r.get('nodes'),depth=r.get('maximum_search_depth'),horizon=r.get('instantiated_prefix_horizon_per_body'),MiB=round(r.get('peak_rss_bytes',0)/2**20,1)))
p=R/'LADDER1168.json'
if p.exists():
    r=read(p);print('ladder',[(a['rung'],a['status']) for a in r['rows']]);print('legacy',[(a['rung'],a['status']) for a in r['runner_up']]);print('nulls',[(a['rung'],[x['status'] for x in a.get('calls',[])]) for a in r['nulls']])
p=R/'EYE_VERDICT1168.json'
if p.exists():print('Eye',read(p)['counts'])
