print('782_FLAT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
def flat_b(ct):
 c=collections.Counter(x for i,body in enumerate(ct)for x in body[R.OPEN[i]:]);n=sum(c.values());assert n==876
 return (83*sum(v*v for v in c.values())-n*n)/n

def run():
 clock('descriptive_flat_before',delivery=True);rr={(r['trial'],r['id']):r for r in rows(G/'main/rows.jsonl')};by=collections.defaultdict(list)
 for q in rows(G/'main/packets.jsonl'):
  r=rr[q['trial'],q['id']];by[q['id']].append(dict(trial=q['trial'],language=q['language'],corner=r['CMm5'],b=flat_b(q['S'])))
 out={}
 for a,v in by.items():
  for lang in ['all','en','fi']:
   vv=[r for r in v if lang=='all'or r['language']==lang];out[a+'/'+lang]=dict(n=len(vv),b=describe([r['b']for r in vv]),corner_b=describe([r['b']for r in vv if r['corner']]),Eye_two_sided=None,B15=None,status='LATE_DESCRIPTIVE_UNAVAILABLE: the four allowlisted committed receipts contain no masked Pearson b target; no nonallowlisted Eye receipt/value was consumed.')
 save('FLAT_B_TABLES.json',dict(groups=out,definition='751 Pearson b=(83*sum(count^2)-876^2)/876 after masking each longest shared opening, keeping divergence. B15 requires an absent authorized Eye target.',counter_fixture=dict(uniform83=[flat_b([[(i+t)%83 for t in range(n)]for i,n in enumerate(L)])])));checkpoint('validation_flat',passed=True)
