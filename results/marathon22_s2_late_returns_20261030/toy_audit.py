from common import *
from physical import codec
clock('Stage2 before independent toy audit')
counts={a:dict(random=0,chars=0,reachable=0,iso0=0,iso3=0) for a in ARMS}
def kernel(a,b):return all((a[i]==a[j])==(b[i]==b[j]) for i in range(len(a)) for j in range(i))
for q in rows(GEN/'toy_paths.jsonl'):
 k=q['key'];z=counts[q['id']]
 if q['suite']=='random':
  x=codec(k,q['pt']);d=codec(k,q['ct'],True)
  assert x['out']==q['ct'] and d['out']==q['pt'] and x['guards']==q['guards'] and x['state']==q['state'];z['random']+=1;z['chars']+=len(q['pt'])
 else:
  left=codec(k,codec(k,q['prefix_left'])['out'],True)['out'];assert left==q['prefix_left']
  a=codec(k,q['word'],start=codec(k,q['prefix_left'])['state'])['out'];b=codec(k,q['word'],start=codec(k,q['prefix_right'])['state'])['out']
  assert a==q['left'] and b==q['right']
  assert kernel(a,b)==q['iso0'] and kernel(a[3:],b[3:])==q['iso3'];z['reachable']+=1;z['iso0']+=kernel(a,b);z['iso3']+=kernel(a[3:],b[3:])
for a,z in counts.items():
 t=read('TOY.json')['arms'][a];assert z['random']==120 and z['reachable']==t['reachable']['paths'] and z['iso0']==t['reachable']['iso0'] and z['iso3']==t['reachable']['iso3']
save('TOY_AUDIT.json',dict(status='PASS',arms=counts,independent='Face-to-site codec and pairwise equality kernels, compared with site-to-face codec and incremental live injection.'))
clock('Stage2 exactness checkpoint')
