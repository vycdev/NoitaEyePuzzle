"""Open only selected historical fields after independent seal; fail on any mismatch."""
import hashlib,json,pathlib,sys
from route453 import GEN,HERE,dump,pin
mode=sys.argv[1]; seal=json.loads((HERE/(mode.upper()+'_SEAL.json')).read_text())
for rel,p in seal['files'].items():assert pin(HERE/rel)==p
rows=json.loads((GEN/(mode+'_scored.json')).read_text()); wanted={(q['id'],q['trial']):q for q in rows}; seen=set(); mismatch=[]
root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/marathon26_return_timing_20261030/generated')
for name,n,sha in [('pilot_packets.jsonl',10374157,'3cb613f85091e21fde26bbacd30998f96ad411669b359c4217ac4f8c85b57c00'),('pilot_scores.jsonl',789814,'20edb4f24f4d8d0d0f518d74d9df7b0b4aa1c1f28043d08a87c0debcf8424788')]:
 b=(root/name).read_bytes();assert len(b)==n and hashlib.sha256(b).hexdigest()==sha
 for line in b.splitlines():
  p=json.loads(line); key=(p['id'],p['trial'])
  if key not in wanted or p['control']:continue
  q=wanted[key];seen.add((name,key))
  if name=='pilot_packets.jsonl':
   fields={'actions':(q['actions'],p['key']['actions']),'source':(q['pt'],p['pt']),'ciphertext':(q['ct'],p['S']),'detector_H':(q['H'],p['H'])}
  else:fields={k:(v,p[k]) for k,v in q['score'].items()}
  for k,(a,b) in fields.items():
   if isinstance(a,float):same=isinstance(b,(float,int)) and abs(a-b)<=1e-9
   else:same=a==b
   if not same:mismatch.append({'id':key[0],'trial':key[1],'field':k})
assert len(seen)==2*len(rows)
dump(HERE/(mode.upper()+'_COMPARISON.json'),dict(records=len(rows),fields='actions, source, ciphertext, H, every independent lag and shared score/floor field',mismatches=mismatch,producer_opened_after_seal=True))
print(mode,'records',len(rows),'mismatches',mismatch,flush=True)
assert not mismatch
