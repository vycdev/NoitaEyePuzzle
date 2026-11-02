from common888 import *
from concurrent.futures import ThreadPoolExecutor
clock('diagnosis_before',limit_s=1800)
oldrows=read(OLD/'B_CURVE.json')['rows'];fail=[r for r in oldrows if r['L']==48 and r['status']=='UNKNOWN'];jobs=[]
for r in fail:
 p=read(OLD/'generated/b_inputs'/(r['id']+'.json'));a=read(OLD/'generated/b_plants'/(r['plant_id']+'.json'));write(G/'inputs'/(p['id']+'.json'),p);write(G/'plants'/(a['id']+'.json'),a);jobs.append((p,a,300,'LU_trace'))
with ThreadPoolExecutor(max_workers=2)as pool:rows=list(pool.map(run_case,jobs))
for r,old in zip(rows,fail):
 z=read(G/'outputs'/(r['id']+'_LU_trace.json'));d=z['diagnosis'];samples=d['conflict_samples'];valid=[x for x in samples if x['reproduced']];far=[x for x in valid if any(x['depth']-l>10 for l in x['core_levels'])]
 r.update(diagnosis=d,old_nodes=old['nodes'],old_deepest=old['deepest'],sampled_replayed=len(valid),sampled_far10=len(far),far10_fraction=len(far)/len(valid)if valid else None)
write(D/'DIAGNOSIS.json',dict(rows=rows,conflict_method='32 reservoir-sampled conflicts/case; subset-minimal direct label restrictions by propagation replay; sufficient conflict core, not necessarily unique or globally minimum. Far means a retained decision more than ten levels before the conflict.',passed=True))
checkpoint('diagnosis_complete',cases=len(rows),deepest=[r['deepest']for r in rows],far10=[r['far10_fraction']for r in rows])
