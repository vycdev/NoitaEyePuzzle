from runtime885 import *
from decision885 import parts
clock('diagnostic_rebuild_before');maps=read(D/'CENSUS.json');sel=read(D/'SELECTION.json')['selected'];out={}
for stage,file in [('pilot','PILOT.json'),('reference_report','REFERENCE_REPORT.json')]:
 folder=G/('reference_report_final'if stage=='reference_report'and(G/'reference_report_final').exists()else stage);rows=[json.loads(l)for l in(folder/'rows.jsonl').open()];z=read(D/file);groups={c:summary([r for r in rows if r['cell']==c])for c in sorted({r['cell']for r in rows})};assert groups==z['groups']
 if stage=='pilot':assert parts(rows,maps,sel)==z['parts']
 out[stage]=dict(rows=len(rows),cells=len(groups),audits=z['audits'],rebuild=True)
# Preserved prefix replay must match all serialized values after the order-only fix.
old=[json.loads(l)for l in(G/'pilot_initial_order/rows.jsonl').open()];new={(r['cell'],r['index']):r for r in[json.loads(l)for l in(G/'pilot/rows.jsonl').open()]}
assert all(r==new[r['cell'],r['index']]for r in old)
out['preserved_prefix']=dict(rows=len(old),identical=True)
r=read(D/'RECHECK.json');r['machine']=out;write(D/'RECHECK.json',r);write(D/'DIAGNOSTIC_REBUILD.json',out);checkpoint('diagnostic_rebuild_complete',rows=sum(v.get('rows',0)for v in out.values()))
