#!/usr/bin/env python3
import hashlib,json,copy
from pathlib import Path
import finalize,instrument
P=Path(__file__).resolve().parent;G=P.parent/'generated'/'continuation';mask=instrument.MASK
cells=['k0','k1','k2','k3','k4','fixed2','free_text'];readers=['K0','LF3','LF4']
shapes=['1'*49,'1'*24+'0'*25,'1'*24+'0'+'1'*13+'0'*11,'1'*24+'0'+'1'*17+'0'*7,mask,mask[:40]+'0'+mask[41:],'1'*24+'0'*17+'1'*8]
rows=[]
def seal(o):return hashlib.sha256(json.dumps(o,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
for i,c in enumerate(cells):
 for reader in readers:
  bits=shapes[i];o={'rep':0,'lang':0,'cell':c,'reader':reader,'bits':bits,'x':[0]*49,'y':[0 if b=='1' else 1 for b in bits]};o['sha256']=seal(o);rows.append(o)
f=G/'barrier.jsonl';f.write_text(''.join(json.dumps(x,separators=(',',':'))+'\n' for x in rows));table=finalize.build(finalize.load(f),1);report=json.dumps(table,sort_keys=True,indent=2)+'\n';(G/'barrier_report.json').write_text(report)
assert report==json.dumps(finalize.build(finalize.load(f),1),sort_keys=True,indent=2)+'\n'
assert instrument.count(mask)['bursts']==[4,4] and instrument.count(mask)['mask'] and not instrument.count(shapes[5])['any13']
mixed='1'*3+'0'*2+'1'+'0'*13+'1'+'0'*17+'1'*12
assert len(mixed)==49 and instrument.count(mixed)==instrument.independent(mixed)
faults={'missing':rows[:-1],'duplicate':rows[:-1]+rows[:1]};bad=copy.deepcopy(rows);bad[0]['bits']='0'+bad[0]['bits'][1:];bad[0]['sha256']=seal({k:v for k,v in bad[0].items() if k!='sha256'});faults['rehash_semantic']=bad
rejected={}
for name,bad in faults.items():
 try:finalize.build(bad,1)
 except ValueError as e:rejected[name]=str(e)
 else:raise RuntimeError('accepted '+name)
fixture=json.loads((P/'FIXTURE.json').read_text());assert set(fixture['rejected'])=={'order','history','guard'}
out={'carriers':len(rows),'rejected':rejected,'mixed_full_carrier':'2/13/17 inequality runs; only runs wholly in the counting window are eligible','fixture':fixture,'report_sha256':hashlib.sha256(report.encode()).hexdigest()};(P/'BARRIER.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
