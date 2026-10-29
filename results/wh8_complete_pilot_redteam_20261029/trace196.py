import json
from pathlib import Path
import physical196 as P
OUT=P.OUT
summary=json.load(open(OUT/'comparison.json')); discord={x['trial'] for x in summary['groups'] if x['WH8']!=x['WH2']}
def trace(k,pt,ct):
 d=k['deck'][:];r=d[:];last=None;prev=-1;wl=0;reset=-8;records=[]
 for t,a in enumerate(pt):
  bank=k['read'][:]
  if last is not None and last in (d[p] for p in bank):
   i=next(i for i,p in enumerate(bank) if d[p]==last);bank[i]=next(p for p in k['guard_order'] if p not in bank and d[p]!=last)
  face=d[bank[a]];assert face==ct[t]
  d=[d[p] for p in k['actions'][a]];r=[r[p] for p in k['S']]
  if a==k['space']:
   if prev==k['parities'][0] and wl%2==k['parities'][1] and t+1-reset>=8:
    before=d[:]; swaps=[]
    if k['id']=='WH2':d=r[:]
    else:
     for p in k['restore_sites']:
      q=d.index(r[p]);swaps.append([p,q]);d[p],d[q]=d[q],d[p]
    records.append({'tick':t+1,'emitted':face,'before':before,'reference':r[:],'after':d[:],'swaps':swaps});reset=t+1
   prev=wl%2;wl=0
  else:wl+=1
  last=face
 assert [x['tick'] for x in records]==P.run(k,pt)[2]
 return records
rows=[]
for line in open(P.ROOT/'pilot_packets.jsonl'):
 q=json.loads(line)
 if q['trial'] in discord and q['id'] in ('WH8','WH2'):
  rows.append({'trial':q['trial'],'arm':q['id'],'messages':[trace(q['key'],pt,ct) for pt,ct in zip(q['pt'],q['S'])]})
assert len(rows)==16
(OUT/'handoff_states.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
print('discordant arm traces',len(rows),'handoffs',sum(len(m) for row in rows for m in row['messages']))
