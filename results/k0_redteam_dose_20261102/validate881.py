from common881 import *
from reuse881 import RECOUNT
from observer881 import first_fail
from inverse881 import decode
from decision881 import finalA,finalB
from checkA881 import oldcodec,normalize
import random

def rows(path):
 with Path(path).open()as f:
  for line in f:yield json.loads(line)
def reset_replay():
 chars=keys=0;path=Path('/Users/vycdev/code/NoitaEyePuzzle/results/k0_arc_bridge_20261102/generated/law_keys/keys.jsonl')
 from rebuild881 import encode
 for q in rows(path):
  k=normalize(q['keys']['K0Q_FIXED']);rng=random.Random(seed('reset-replay',q['trial']))
  for length in L:
   pt=[rng.randrange(len(k['read']))for _ in range(length)];a,g=encode(pt,k);b,h=oldcodec(k,pt);assert a==b and g==h and decode(a,k)==pt;chars+=length
  keys+=1
 write(D/'A_ENCODER_RESET_REPLAY.json',dict(keys=keys,bodies=9*keys,characters=chars,byte_identical=True,reset='independent initial deck for each published body length'))
def validate(stage,part):
 clock(part+'_'+stage+'_validation_before');folder=G/(part+'_'+stage);rr=list(rows(folder/'rows.jsonl'));counts=collections.Counter();seen=collections.defaultdict(collections.Counter);corners=0;chars=0
 for p in rows(folder/'packets.jsonl'):
  r=p['row'];c=r['cell'];lang=r['language']
  if seen[c][lang]>=8 and not r['CMm5']:continue
  z,H=RECOUNT.recount(p['S']);assert H==p['H'],'MAXIMAL_WINDOWS'
  assert all(z[k]==v for k,v in r.items()if k in z),[(k,v,z[k])for k,v in r.items()if k in z and z[k]!=v]
  assert first_fail(r)==r['first_fail']and (first_fail(r)=='PASS')==r['LATE5']
  for b,s in zip(p['pt'],p['S']):assert decode(s,p['key'])==b;chars+=len(b)
  counts[c]+=1;seen[c][lang]+=1;corners+=bool(r['CMm5'])
 assert all(v['en']>=8 and v['fi']>=8 for v in seen.values()),seen
 if part=='A':
  checks=dict(encoder=read(D/'A_CROSSCHECKS.json')['byte_identical'],counters=not read(D/'A_CROSSCHECKS.json')['counter_differences'],sampler=read(D/'A_SAMPLER.json')['passed']);rebuild=finalA(rr,dict(complete=True,powered=True),checks)
 else:
  plans=read(D/'B_PLANS.json')['cells']
  if stage=='main':
   for c,v in read(D/'B_MAINPLANS.json')['cells'].items():
    if v['status']!='MATCHED':plans[c]=v
  rebuild=finalB(rr,plans,dict(complete=True,powered=True))
 old=read(D/(part+'_'+stage.upper()+'.json'));assert {k:v for k,v in old.items()if k!='seconds'}==rebuild,'FINAL_TABLE_REBUILD'
 write(D/(part+'_'+stage.upper()+'_VALIDATION.json'),dict(passed=True,balanced_blocks_and_corners=dict(counts),language_counts={c:dict(v)for c,v in seen.items()},recounted_corner_packets=corners,decoded_characters=chars,verdict_tables_rebuilt_equal=True,rows=len(rr)));checkpoint(part+'_'+stage+'_validation_complete',counts=dict(counts),characters=chars)
if __name__=='__main__':reset_replay()if sys.argv[1]=='reset'else validate(sys.argv[2],sys.argv[1])
