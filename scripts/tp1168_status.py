"""Read only this task's receipts; no process inventory or original Eye access."""
from tp1168_common import *
now=dt.datetime.now(dt.timezone.utc);print(now.isoformat(),f'awake={(now-START).total_seconds()/60:.2f}min',f'remaining={(DEADLINE-now).total_seconds()/60:.2f}min')
for p in sorted((G/'outputs').glob('*.json.progress.json')):
    if Path(str(p).removesuffix('.progress.json')).exists():continue
    r=read(p);print(p.name.removesuffix('.json.progress.json'),dict(seconds=round(r.get('elapsed_seconds',0),1),nodes=r.get('nodes'),depth=r.get('maximum_search_depth'),horizon=r.get('instantiated_prefix_horizon_per_body'),MiB=round(r.get('peak_rss_bytes',0)/2**20,1)))
p=R/'LADDER1168.json'
if p.exists():
    r=read(p);print('ladder',r['status'],'L*',r.get('Lstar'))
p=R/'EYE_VERDICT1168.json'
if p.exists():
    for row in read(p)['counts']:
        cells=[]
        for kind in ('Eye','iid','conditioned','parent_null'):
            c=row[kind]['counts'];cells.append(kind+':'+('/'.join(str(c.get(k,0)) for k in ('SAT','UNSAT','CAPPED','UNRUN'))))
        print(row['horizon'],' '.join(cells),'[S/U/C/unrun]')
