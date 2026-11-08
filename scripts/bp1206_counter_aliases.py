"""Read-only application of the exact quotient to exposed1203 work counters."""
from bp1206_common import *
import bisect
cfg=read(ROOT/'results/basemem_1203_20261108/BASEMEM1203.json')['designs'][0]
assert len(cfg['periods'])*len(cfg['ranks'])==64 and cfg['multipliers']==list(range(1,83))and cfg['shifts']==list(range(83))and len(cfg['powers'])==40
positions=[];eindex=cfg['powers'].index(1);bank=82*40*83
for b in range(64):
 for u in range(42,83):
  for c in range(83):positions.append(b*bank+(u-1)*40*83+eindex*83+c+1)
assert len(positions)==217792 and positions==sorted(positions)
rows=[]
for r in read(ROOT/'results/basemem_1203_20261108/PROFILE1203.json')['rows']:
 n=r['outer_settings_entered'];a=bisect.bisect_right(positions,n);rows.append(dict(tag=r['tag'],raw_entered=n,entered_aliases=a,distinct_representatives_entered=n-a,alias_fraction_entered=a/n,status=r['status'],original_seconds=r['seconds']))
dump('COUNTER_ALIASES1206',dict(rows=rows,full_raw=17423360,full_aliases=217792,full_representatives=17205568,post_answer=True,read_only=True,Eye_imports=0,scope='Exact duplicate positions among entered1203 tuples. A last entered tuple may be incomplete; representative counts are work accounting, not certified rejection counts or first-death horizons.',independent_sorted_position_count=len(positions)))
print(json.dumps(rows),flush=True)
