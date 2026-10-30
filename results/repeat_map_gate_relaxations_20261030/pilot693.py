import json,time,pathlib,datetime
from census693 import *
from analysis693 import tables,render
from bootstrap693 import sample_matrices,intervals
from check_full693 import independent_tables,independent_resamples,independent_intervals,independent_render
from physical693 import verify
from structural693 import discover,floors
import numpy as np
G=D/'generated';start=time.monotonic();items,loading=load_pilot();t=time.monotonic();rows=[compact(p,r) for p,r in items];dual=time.monotonic()-t
(G/'pilot_own_rows.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows))
for c,(_,r) in zip(rows,items):check(c,r)
t=time.monotonic();points=tables(rows);markdown=render(points);write=time.monotonic()-t
(G/'PILOT_TABLES.md').write_text(markdown);(G/'PILOT_TABLES.json').write_text(json.dumps(points,sort_keys=True,separators=(',',':'))+'\n')
t=time.monotonic();other=independent_tables(rows);assert points==other and independent_render(other)==markdown;check_seconds=time.monotonic()-t
t=time.monotonic();mat=sample_matrices(rows);boot=intervals(mat);resample=time.monotonic()-t
(G/'PILOT_BOOTSTRAP.json').write_text(json.dumps(boot,sort_keys=True,separators=(',',':'))+'\n')
t=time.monotonic();mat2=independent_resamples(rows);boot2=independent_intervals(mat2);assert all(np.array_equal(mat[k],mat2[k]) for k in mat) and boot==boot2;rebuild=time.monotonic()-t
# Independently discover, reconstruct floors and execute physical inverse/forward on a five-arm block.
t=time.monotonic();trial=items[0][0]['trial'];audits=[]
for p,r in items:
 if p['trial']!=trial:continue
 H=discover(p['S']);assert H==p['H'];f=floors(p['S'],H)
 for k,v in f.items():assert r[k]==v,(p['id'],k,r[k],v)
 n=verify(p);audits.append({'trial':p['trial'],'arm':p['id'],'characters':n})
assert len(audits)==5
physical=time.monotonic()-t
result={'status':'PASS','trial_ids':list(dict.fromkeys(x['trial'] for x in rows)),'packets':len(rows),'languages':{s:len({r['trial'] for r in rows if r['language']==s}) for s in ('en','fi')},'books':sorted({str(r['book']) for r in rows}),'archive_loading_seconds':loading,'dual_graph_lag_seconds':dual,'table_seconds':write,'independent_table_seconds':check_seconds,'resample_seconds':resample,'independent_resample_seconds':rebuild,'discovery_floor_physical_five_packets_seconds':physical,'audits':audits,'total_seconds':time.monotonic()-start,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
(D/'PILOT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
