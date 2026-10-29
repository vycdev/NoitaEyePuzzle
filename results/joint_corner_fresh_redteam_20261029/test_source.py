import json,itertools,copy
from source import build,tree,PREFIX
from replay229 import PATH
with open(PATH) as f: old=[json.loads(x) for x in itertools.islice(f,24)]
with open('results/joint_corner_fresh_redteam_20261029/generated/historical_base.jsonl') as f: records=[json.loads(x) for x in f]
for rec in records:
 for level in ('S0','S1'):
  p=build(rec,level,229000000);q=next(x for x in old if x['trial']==rec['trial'] and x['source_level']==level)
  assert p['pt']==q['pt'] and p['events']==q['baseline_events'] and p['edits']==q['edits'] and p['attempts']==q['structural_attempts']
  assert tree(p['pt'])==PREFIX
# The second opportunity adds genuine events on a fixed saved base and they survive source placement.
assert any(len(build(r,'S1',229000000)['events'])>len(build(r,'S0',229000000)['events']) for r in records)
print('PASS source replay: 4 levels, entire edits/events, rejected attempt counts and opening trees; added optional event')
from source import jsrng
one=two=both=0
for i in range(2048):
 a=jsrng([236000000,'test-first',i]).below(1000000)<600000
 b=jsrng([236000000,'test-second',i]).below(1000000)<600000
 one+=a;two+=b;both+=a and b
assert 1100<one<1360 and 1100<two<1360 and 650<both<830 and 1.8<(one+two)/one<2.2
print('PASS doubled independent opportunities',one,two,both)
