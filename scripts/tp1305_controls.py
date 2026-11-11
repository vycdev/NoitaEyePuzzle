"""Known-move positive and contradictory-pin exact-adapter controls."""
from tp1305_common import *

def run():
 background();clock('controls_before');rows=[]
 for n in (59,83):
  key,_=keygen(130500090+n,n);rng=random.Random(130500+n);pt=[[rng.randrange(27) for _ in range(l)] for l in L];pos=inverse(key['q'])
  base=dict(n=n,a=27,readers=readers(n),language='en',ciphertext=encrypt(pt,key,n),crib=pt,fixed_T=key['T']);assert certificate(base,key,pt)
  for arm in ('correct','wrong'):
   seen=sorted({y for row in base['ciphertext'] for y in row});assert len(seen)>=n//2
   pins={y:pos[y] for y in seen[:n//2]}
   if arm=='wrong':u,v=seen[:2];pins[u],pins[v]=pins[v],pins[u]
   tag=f'control_{n}_{arm}';ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');write(ip,dict(base,partial_names=pins));ch=child([PY,'-B',str(ROOT/'scripts/tp1305_exact.py'),ip,op,30],tag,31);assert ch['returncode']==0
   out=read(op)
   if arm=='correct':
    assert out['status']=='SAT' and out['keys'];got=out['keys'][0];assert certificate(base,dict(q=inverse(got['q']),T=got['T']),pt)
   else:assert out['status']=='UNSAT' and not out['keys']
   rows.append(dict(n=n,arm=arm,status=out['status'],seconds=out['total_seconds'],output=pin(op)))
 dump('EXACT_ADAPTER_CONTROLS',dict(status='PASS',rows=rows,known_key_roundtrips=2,characters=2054,wrong_pin_contradictions=2));checkpoint('CONTROLS')
if __name__=='__main__':run()
