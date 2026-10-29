#!/usr/bin/env python3
"""Independent structural and gather/decode audit of sealed step 259 outputs."""
import json,hashlib,datetime
from pathlib import Path
root=Path(__file__).resolve().parents[1];o=root/'results/cycle3_small_r1_cpsat_screen_20261029';g=o/'generated';seal=json.loads((o/'OUTPUT_SEAL.json').read_text());out=[]
for row in seal['rows']:
 s=row['seed'];p=json.loads((g/f'packet_{s}.json').read_text());data=(g/f'output_{s}.json').read_bytes();assert hashlib.sha256(data).hexdigest()==row['output']['sha256'];r=json.loads(data);n=p['n'];read=p['reads']
 if r['status'] not in ('OPTIMAL','FEASIBLE'):out.append({'seed':s,'status':r['status']});continue
 k=r['key'];deck=k['deck'];acts=k['actions'];assert sorted(deck)==list(range(n)) and len(acts)==len(read)
 for a,t in enumerate(acts):
  assert len(t)==n and sorted(t)==list(range(n));changed=[i for i,v in enumerate(t) if i!=v]
  assert len(changed) in (0,3)
  if changed:assert all(t[i] in changed for i in changed) and t[t[t[changed[0]]]]==changed[0]
  assert all((t[b]+1)%n!=read[a] for b in read)
 assert p['shuffle']==[(i+1)%n for i in range(n)]
 for word,cipher in zip(p['words'],p['cipher']):
  d=deck[:];decoded=[]
  for a,c in zip(word,cipher):
   assert d[read[a]]==c
   options=[i for i,r in enumerate(read) if d[r]==c];assert options==[a];decoded.append(options[0]);d=[d[(acts[a][i]+1)%n] for i in range(n)]
  assert decoded==word
 out.append({'seed':s,'status':r['status'],'deck_permutation':True,'complete_identity_or_oriented_three_cycles':True,'all_bank_ejections':True,'gather_reencryption_and_decode':True,'ticks':sum(map(len,p['words']))})
(o/'INDEPENDENT_AUDIT.json').write_text(json.dumps({'rows':out,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
print('independent audit:',len(out),'passed')
