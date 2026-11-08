"""Report-only unique-prefix accounting over sealed pilot node events."""
from sp1198_common import *
def main():
 p=read(R/'PILOT1198.json');out=[]
 for row in p['rows']:
  seal=read(ROOT/row['profile']['seal']['path']);events=read(seal['output']['path']);ep=ROOT/seal['events']['path'];assert pin(ep)==seal['events'];rr=[json.loads(l) for l in ep.read_text().splitlines()];levels=[]
  for d in sorted({r['depth'] for r in rr}):
   xs=[r for r in rr if r['depth']==d];last={tuple(r['prefix']):r for r in xs};cc=collections.Counter(r['reason'] for r in last.values());times=sorted(r['seconds'] for r in xs)
   levels.append(dict(depth=d,visits=len(xs),distinct_prefixes=len(last),distinct_last_open=cc['open'],distinct_last_pruned=len(last)-cc['open'],last_prune_reasons={k:v for k,v in cc.items() if k!='open'},visit_prune_reasons=dict(collections.Counter(r['reason'] for r in xs)),ng_store_min=min(r['nogoods'] for r in xs),ng_store_max=max(r['nogoods'] for r in xs),median_extension_seconds=statistics.median(times),p95_extension_seconds=times[min(len(times)-1,int(.95*len(times)))]))
  observed={tuple(r['prefix']):r['reason'] for r in rr};observed[()]='open' if not events.get('root_conflict') else 'fixed_point';children=collections.defaultdict(set)
  for q in observed:
   if q:children[q[:-1]].add(q[-1])
  frontier=collections.Counter();true=None;true_kept=None
  if row['kind']=='plant':
   dev=read(ROOT/'results/lpfront_1188_20261108/DEV_INPUT_SEAL1188.json')['packets'][int(row['tag'][-1])];a=read(ROOT/dev['packet']['answer']['path']);true=tuple(a['plaintext'][0][:12]);true_kept=False
   assert not any(all(t<len(true) and mask&(1<<true[t]) for t,mask in ng) for ng in events['nogoods']), 'A learned pilot nogood contradicts the planted witness'
  for q,reason in observed.items():
   if reason!='open' or any(observed.get(q[:k])!='open' for k in range(len(q))):continue
   pending=[q] if len(q)>=12 or not children[q] else [q+(v,) for v in range(27) if v not in children[q]]
   for head in pending:
    frontier[len(head)]+=1
    if true is not None and true[:len(head)]==head:true_kept=True
  # Chunk scheduling can finish its complete fallback tree at depth1 while its
  # breadth-layer completed_depth stays0. The pilot has0plantwins regardless.
  iid_dead=row['kind']=='iid' and (events.get('root_conflict',False) or (events['status']=='COMPLETE' and levels and levels[0]['depth']==1 and levels[0]['distinct_prefixes']==27 and levels[0]['distinct_last_open']==0))
  out.append(dict(mode=row['mode'],tag=row['tag'],kind=row['kind'],levels=levels,conservative_frontier_by_depth=dict(frontier),conservative_frontier_total=sum(frontier.values()),true_prefix_in_conservative_frontier=true_kept,iid_proved_dead=iid_dead,full_key_win=row['win'],nogoods=row['profile']['nogoods'],ng_hits=row['profile']['ng_hits'],ng_reuse_rate=row['profile']['ng_reuse_rate'],tree_seal=row['profile']['seal']))
 write(R/'PILOT_PROFILE1198.json',dict(report_only=True,rows=out,original_pilot=pin(R/'PILOT1198.json'),decision_unchanged=True,rule='Counts are visits and distinct evaluated unit prefixes, not exact legal-prefix counts or a complete unexamined frontier. Last-open entries are conservative until revisited against newer nogoods. Word scheduling may revisit an intermediate prefix across many chunks. Both iid fallback trees die; zero plant wins makes all modes unpowered independently of scheduler-specific completed_depth.'))
if __name__=='__main__':main()
