import hashlib,json
from pathlib import Path
P=Path(__file__).parent;g=P/'generated';src=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl')
assert hashlib.sha256(src.read_bytes()).hexdigest()=='5b09b19d5a186161110146529c8820e58c90ce779bd105424292aacb67ac74a3'
rows=[]
with src.open() as f:
 for line in f:
  q=json.loads(line)
  if q['id']=='TB3' and sum(r['language']==q['language'] for r in rows)<4:rows.append(q)
  if len(rows)==8:break
assert len(rows)==8
(g/'saved8.jsonl').write_text(''.join(json.dumps(q,separators=(',',':'))+'\n' for q in rows))
jobs=[{k:q[k] for k in ('id','trial','m','level','c','stage')} for q in rows[:2]]
(g/'replay_jobs.json').write_text(json.dumps(jobs))
print('prepared saved IDs',[(q['trial'],q['language']) for q in rows])
