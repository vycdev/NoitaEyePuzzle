"""Compact per-layer wall/conflict/clause/retraction receipts for every child."""
from sc1289_common import *

def main():
 clock('collect_layer_statistics');rows=[]
 for ip in sorted((G/'inputs').glob('*.json')):
  p=read(ip)
  if 'target_depth' not in p:continue
  op=G/'outputs'/ip.name;lp=Path(str(op)+'.layers.json');sp=Path(str(op)+'.sat.jsonl')
  if not lp.exists():continue
  out=read(op);layers=read(lp);calls=[json.loads(z) for z in sp.read_text().splitlines()] if sp.exists() else []
  for depth in sorted({z['depth'] for z in layers['layers']}):
   entries=[z for z in layers['layers'] if z['depth']==depth];sat=[z for z in calls if z['depth']==depth]
   done=any(z.get('complete') for z in entries)
   seconds=sum(z.get('seconds',max(0,(z.get('finished_seconds') or (entries[i+1]['started_seconds'] if i+1<len(entries) else out['seconds']))-z['started_seconds'])) for i,z in enumerate(entries))
   rows.append(dict(model_sha256=sha(json.dumps(next(z['model'] for z in entries if z.get('complete')),sort_keys=True).encode()) if done else None,case=p['curve_case'],child=ip.stem,target_depth=p['target_depth'],depth=depth,is_target=depth==p['target_depth'],complete=done,seconds=seconds,native_seconds=sum(z['seconds'] for z in sat),conflicts=sum(z['stats']['conflicts'] for z in sat),clauses=sat[-1]['clauses'] if sat else None,retractions=sum(z['depth']==depth for z in layers['released']),native_calls=len(sat),status='SAT_PREFIX' if done else out['status'],stats_lower_bound=out.get('reason')=='STRICT_LAYER_CHILD_CAP'))
 dump('LAYER_DETAIL',dict(rows=rows,scope='Earlier layers repeat inside each independent target child to preserve native learning and the same assumption history. Only target rows enter regressions. If a target is never reached, its earlier stalled layer appears here; it is not assigned a fictitious target cost.'))
 groups=collections.defaultdict(list)
 for row in rows:groups[(row['case'].removesuffix('extension'),row['depth'])].append(row)
 dump('REPLAY_VARIATION_FINAL',dict(rows=[dict(case=name,depth=depth,completed_replays=sum(r['complete'] for r in rr),distinct_completed_models=len({r['model_sha256'] for r in rr if r['complete']}),minimum_seconds=min(r['seconds'] for r in rr),maximum_seconds=max(r['seconds'] for r in rr),capped_replays=sum(not r['complete'] and r['status']=='CAPPED' for r in rr)) for (name,depth),rr in sorted(groups.items())]))
 checkpoint('COLLECT',rows=len(rows));print('COLLECTED',len(rows),'layer rows')
if __name__=='__main__':main()
