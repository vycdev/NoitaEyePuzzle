import json,time
import anatomy634 as a
from slow_graph634 import recount
from execute634 import SRC

a.stamp('before_slow_graph');validation=json.loads((a.P/'VALIDATION.json').read_text());ids=set(validation['replay_blocks']);q=[json.loads(s) for s in SRC.open()];rows={(x['trial'],x['id']):x for x in json.loads((a.G/'measurements.json').read_text())};diff=[];count=0;t=time.monotonic()
for x in q:
    if x['trial'] not in ids or x.get('FAIL'):continue
    slow=recount(x['S'],x['H']);original=rows[x['trial'],x['id']];count+=1
    for k,v in slow.items():
        if v!=original[k]:diff.append({'trial':x['trial'],'id':x['id'],'field':k,'slow':v,'original':original[k]})
validation['slow_graph']={'carriers':count,'elapsed_seconds':time.monotonic()-t,'differences':diff};validation['status']='DISCREPANCY' if diff or validation['archived_differences'] else 'PASS';a.dump(a.P/'VALIDATION.json',validation);a.stamp('slow_graph_checkpoint')
