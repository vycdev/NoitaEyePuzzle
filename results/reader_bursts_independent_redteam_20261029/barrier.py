#!/usr/bin/env python3
import json,hashlib,copy
from pathlib import Path
import finalize,instrument
P=Path(__file__).resolve().parent
cells=['k0','k1','k2','k3','k4','fixed2','free_text'];readers=['K0','LF3','LF4']
shapes=['1'*49,'1'*24+'0'*25,'1'*24+'0'+'1'*13+'0'*11,'1'*24+'0'+'1'*17+'0'*7,instrument.MASK,instrument.MASK[:40]+'0'+instrument.MASK[41:],'1'*24+'0'*17+'1'*8]
rows=[]
for i,c in enumerate(cells):
    for r in readers:
        bits=shapes[i]; obj={'rep':0,'lang':0,'cell':c,'reader':r,'bits':bits,'x':[0]*49,'y':[0 if z=='1' else 1 for z in bits]}; obj['sha256']=hashlib.sha256(json.dumps(obj,separators=(',',':')).encode()).hexdigest();rows.append(obj)
p=P/'generated'/'barrier.jsonl';p.write_text(''.join(json.dumps(x)+'\n' for x in rows));result=finalize.build(finalize.load(p),1)
report=json.dumps(result,sort_keys=True,indent=2)+'\n';(P/'generated'/'barrier_report.json').write_text(report)
assert report==json.dumps(finalize.build(finalize.load(p),1),sort_keys=True,indent=2)+'\n'
assert instrument.count(shapes[4])['bursts']==[4,4] and instrument.count(shapes[0])['any13']
faults={'missing':rows[:-1],'duplicate':rows[:-1]+rows[:1]}
bad=copy.deepcopy(rows);bad[0]['bits']='0'+bad[0]['bits'][1:];obj={k:v for k,v in bad[0].items() if k!='sha256'};bad[0]['sha256']=hashlib.sha256(json.dumps(obj,separators=(',',':')).encode()).hexdigest();faults['semantic_rehashed']=bad
rejected={}
for name,bad in faults.items():
    try: finalize.build(bad,1)
    except ValueError as e: rejected[name]=str(e)
    else: raise RuntimeError('fault accepted '+name)
(P/'BARRIER.json').write_text(json.dumps({'report_sha256':hashlib.sha256(report.encode()).hexdigest(),'faults':rejected,'semantic_fault_test':'INSTRUMENT.json','synthetic_carriers':True},indent=2)+'\n')
