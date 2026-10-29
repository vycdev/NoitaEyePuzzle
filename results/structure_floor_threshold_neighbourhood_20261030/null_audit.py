#!/usr/bin/env python3
"""Audit saved null protections; no regeneration, corpus, or floor census."""
import collections,hashlib,json
from pilot_partial import SRC,EXPECTED
assert hashlib.sha256((SRC/'main.jsonl').read_bytes()).hexdigest()==EXPECTED['main.jsonl']
assert hashlib.sha256((SRC/'main_closed.jsonl').read_bytes()).hexdigest()==EXPECTED['main_closed.jsonl']
groups=[json.loads(x) for x in (SRC/'main.jsonl').read_text().splitlines()]
rows={}
for line in (SRC/'main_closed.jsonl').read_text().splitlines():
 q=json.loads(line)['row'];k=(q['trial'],q['arm'],q['control']);assert k not in rows;rows[k]=q
ids={g['trial'] for g in groups};assert len(ids)==64 and collections.Counter(g['language'] for g in groups)=={'en':32,'fi':32}
n=0;changes=[]
for g in groups:
 for arm in ('K0','LF4'):
  a=rows[g['trial'],arm,False];b=rows[g['trial'],arm,True];assert a['S']==g['arms'][arm]['S'] and a['language']==b['language']==g['language']
  S,T,H=a['S'],b['S'],a['H'];p=b['null_info']['permutation'];assert sorted(p)==list(range(83))
  fixed=[set() for s in S];block=[set() for s in S]
  for i,s in enumerate(S):
   for j,t in enumerate(S):
    if i==j:continue
    d=next((k for k,(x,y) in enumerate(zip(s,t)) if x!=y),min(len(s),len(t)))
    fixed[i].update(range(min(len(s),d+1)))
  for h in H:block[h['i']].update(range(h['start'],h['end']));block[h['j']].update(range(h['other_start'],h['other_end']))
  for i,(s,t) in enumerate(zip(S,T)):
   assert len(s)==len(t) and collections.Counter(s)==collections.Counter(t)
   assert all(s[k]==t[k] for k in fixed[i]) and all(t[k]==p[s[k]] for k in block[i]) and all(x!=y for x,y in zip(t,t[1:]))
  changes.append(sum(x!=y for s,t in zip(S,T) for x,y in zip(s,t)));n+=1
assert n==128
print(json.dumps({'groups':len(groups),'en':32,'fi':32,'nulls_audited':n,'protected_span_source':'own original H, not null redetections','fixed_prefix_fork_histograms_permutation_no_double':True,'changed_positions_min':min(changes),'changed_positions_max':max(changes),'physical_replays':0},sort_keys=True))
