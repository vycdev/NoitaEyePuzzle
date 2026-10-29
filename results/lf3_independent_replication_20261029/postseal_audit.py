"""Additional post-seal verification; does not alter frozen measurements."""
from pathlib import Path
from collections import Counter
from itertools import combinations
import hashlib,json
O=Path(__file__).resolve().parent;G=O/'generated'
raw=[json.loads(s)['row'] for s in (G/'main_closed.jsonl').read_text().splitlines()];base={(r['trial'],r['arm']):r for r in raw if not r['control']};counts={'originals':len(base),'nulls':0,'blocks':0,'locked_positions':0,'free_positions':0,'changed_positions':0,'accepted':0,'proposals':0,'duplicate_null_parents':0,'doubles':0}
for r in raw:
 S=r['S'];counts['doubles']+=sum(a==b for s in S for a,b in zip(s,s[1:]))
 for h in r['H']:
  x=S[h['i']][h['start']:h['end']];y=S[h['j']][h['other_start']:h['other_end']];mapping=dict(h['arrows']);assert len(x)==len(y)==h['length'] and len(mapping)==len(set(mapping.values())) and all(mapping[a]==b for a,b in zip(x,y));counts['blocks']+=1
 if not r['control']:continue
 counts['nulls']+=1;o=base[r['trial'],r['arm']];T=S;A=o['S'];info=r['null_info'];P=info['perm'];assert sorted(P)==list(range(83));locked=[set(range(n+1)) for n in (24,24,24,5,9,5,20,20,20)]
 for h in o['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   for t in range(start,start+h['length']):locked[i].add(t);assert T[i][t]==P[A[i][t]]
 for i,(s,t) in enumerate(zip(A,T)):
  assert Counter(s)==Counter(t) and s[:(24,24,24,5,9,5,20,20,20)[i]+1]==t[:(24,24,24,5,9,5,20,20,20)[i]+1]
 free=sum(len(s)-len(m) for s,m in zip(A,locked));changed=sum(a!=b for s,t in zip(A,T) for a,b in zip(s,t));assert free==info['free_positions'] and changed==info['changed_positions'] and info['proposals']==2048
 counts['free_positions']+=free;counts['locked_positions']+=sum(map(len,locked));counts['changed_positions']+=changed;counts['accepted']+=info['accepted'];counts['proposals']+=info['proposals'];counts['duplicate_null_parents']+=A==T
assert counts['originals']==counts['nulls']==192 and counts['doubles']==0
seal=json.loads((O/'MAIN_SEAL.json').read_text());blob=(G/'main_closed.jsonl').read_bytes();assert hashlib.sha256(blob).hexdigest()==seal['closed']['sha256']
ref=(O/'late_reference_encoder.cjs').read_bytes();expected='cf16c7a92c89c8e86b96dca7be41d82055e577c123d58fe14de264a3e262f9f7';assert hashlib.sha256(ref).hexdigest()==expected
late=json.loads((O/'LATE_REFERENCE.json').read_text());assert late['groups']==64 and not late['discrepancies']
(O/'POSTSEAL_AUDIT.json').write_text(json.dumps({'counts':counts,'seal_unchanged':True,'late_reference_sha256':expected,'scope':'post-seal independent block masks, histograms, physical arrows, free and changed counts; accepted counts verified by frozen deterministic replay'},indent=2)+'\n')
print(json.dumps(counts))
