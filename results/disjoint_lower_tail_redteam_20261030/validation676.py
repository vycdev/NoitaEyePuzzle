import json,time,subprocess,sys
from rebuild676 import *
from census676 import measure
from core652 import floors
import run652
clock('validation_before');design=json.loads((D/'DESIGN.json').read_text());audit={}
for s,d in design.items():
 clock('validation_'+s+'_before');ts=d['trials'];sel=set([t for t in ts if t%9<3][:8]+[t for t in ts if t%9>=3][:8]);qs=[q for q in load_packets(s) if q['trial'] in sel];assert len(qs)==16*len(d['arms']);books=sorted({q['book']['id'] for q in qs});assert books==d['books']
 t=time.monotonic();lookup={(r['trial'],r['id']):r for r in json.loads((G/f'rows_{s}.json').read_text())}
 for q in qs:
  row=measure(q,s);assert row==lookup[q['trial'],q['id']] and floors(q['S'],q['H'],True)==row['floors']
 inp=G/f'validation_{s}.jsonl';out=G/f'validation_{s}_discovery.jsonl';inp.write_text(''.join(json.dumps({'study':s,'id':q['id'],'trial':q['trial'],'S':q['S']})+'\n' for q in qs));subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'discover676.cjs'),str(inp),str(out)],check=True)
 results=[json.loads(line) for line in out.open()];assert len(results)==len(qs)
 for q,z in zip(qs,results):assert q['H']==z['H']
 discovery_seconds=time.monotonic()-t;t=time.monotonic();reg=run652.replay(s,8,'validation676')
 for q in reg:assert measure(q,s)==lookup[q['trial'],q['id']]
 audit[s]={'trials':sorted(sel),'books':books,'arms':d['arms'],'slow_carriers':len(qs),'slow_seconds':discovery_seconds,'regenerated_packets':len(reg),'replay_seconds':time.monotonic()-t,'seed_trials':run652.balanced_trials(s,8),'status':'PASS'};clock('validation_'+s+'_checkpoint')
save('VALIDATION.json',{'studies':audit,'status':'PARTIAL','remaining':'Independent consumer rebuild and comparison of report fields.'});clock('validation_checkpoint')
