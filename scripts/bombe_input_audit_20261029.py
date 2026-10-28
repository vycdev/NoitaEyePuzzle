"""Audit complete synthetic input cohorts, their opening relationships and source separation."""
import sys
sys.dont_write_bytecode=True
from affine_bombe_20261029 import *
from bombe_data_20261029 import PREFIX,lcp,independent_encode
rows=[];bad=[];allkeys=set();packets=0;chars=0
for suite in ['pilot','benchmark','swap','long']:
 ps=read(GEN/f'{suite}_plants.json');inp=read(OUT/f'B_{suite.upper()}_INPUTS.json');count=0;wrong=0
 for p in ps:
  k=hashlib.sha256(json.dumps(p['key'],sort_keys=True).encode()).hexdigest();assert k not in allkeys;allkeys.add(k);packets+=1
  assert [independent_encode(row,p['key'],p['law']) for row in p['plaintext']]==p['ciphertext'];chars+=1027
 for item in inp['rows']:
  p=ps[item['packet']]
  for ci,c in enumerate(read(GEN/(item['stem']+'.cases.json'))):
   q=c['known'];actual=[lcp(q[i],q[j]) for i,j in itertools.combinations(range(9),2)];expected=[min(n,len(q[i]),len(q[j])) for (i,j),n in zip(itertools.combinations(range(9),2),PREFIX)]
   if actual!=expected:bad.append(dict(suite=suite,stem=item['stem'],case=ci,kind=c['kind'],actual=actual,expected=expected))
   count+=1;wrong+=c['kind']!='true'
 rows.append(dict(suite=suite,packets=len(ps),cribs=count,wrong=wrong))
put(OUT/'B_INDEPENDENT_INPUT_AUDIT.json',dict(rows=rows,unique_key_packets=packets,independent_reencrypted_characters=chars,all_keys_distinct=True,bad_opening_relationships=bad,clock=clock('stage4 complete synthetic-input physical/tree audit')))
print(json.dumps(dict(rows=rows,bad=len(bad),packets=packets,characters=chars)),flush=True)
assert not bad,bad
