#!/usr/bin/env python3
import json,hashlib,datetime
from pathlib import Path
R=Path(__file__).resolve().parent;G=R/'generated';rows=[]
for entry in json.loads((R/'OUTPUT_SEAL.json').read_text())['rows']:
 seed=entry['seed'];p=json.loads((G/f'packet_{seed}.json').read_text());raw=(G/f'output_{seed}.json').read_bytes();assert len(raw)==entry['hash']['bytes'] and hashlib.sha256(raw).hexdigest()==entry['hash']['sha256'];o=json.loads(raw);assert o['status']=='SAT';key=o['key'];n=p['n'];rs=p['reads'];d0=key['deck'];ts=key['actions'];assert sorted(d0)==list(range(n)) and len(ts)==len(rs)
 checks=0
 for a,t in enumerate(ts):
  assert sorted(t)==list(range(n));m=[i for i in range(n) if t[i]!=i];assert not m or len(m)==3 and t[t[t[m[0]]]]==m[0]
  for r in rs:assert (t[r]+1)%n!=rs[a];checks+=1
 ticks=0;bad=0;decode_bad=0
 for word,cs in zip(p['words'],p['cipher']):
  d=d0[:]
  for a,c in zip(word,cs):
   bad+=d[rs[a]]!=c;hits=[i for i,r in enumerate(rs) if d[r]==c];decode_bad+=hits!=[a];ticks+=1
   t=ts[a];d=[d[(t[j]+1)%n] for j in range(n)]
 assert bad==decode_bad==0
 rows.append({'seed':seed,'ticks':ticks,'residuals':bad,'decode_mismatches':decode_bad,'universal_ejection_checks':checks,'deck_permutation':True,'actions_legal':True})
assert sum(x['ticks'] for x in rows)==576
(R/'INDEPENDENT_AUDIT.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'rows':rows,'ticks':sum(x['ticks'] for x in rows),'residuals':0,'decode_mismatches':0,'universal_ejection_checks':sum(x['universal_ejection_checks'] for x in rows)},indent=2,sort_keys=True)+'\n')
