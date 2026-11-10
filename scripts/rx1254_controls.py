"""Finite marginal comparison and exact certificate controls before power tests."""
from rx1254_run import *
import numpy as np

def tiny_expected(p):
 n=p['n'];a=p['a'];domains=[]
 for j in range(a):
  choices=[]
  for row in itertools.permutations(range(n)):
   T=[list(range(n)) for _ in range(a)];T[j]=list(row)
   if model.legal(T,n,a,2):choices.append(list(row))
  domains.append(choices)
 marg=np.zeros((a,n,n));count=0;tested=0
 for tables in itertools.product(*domains):
  tested+=1
  if model.physical(p['crib'],tables,p['fixed_q'],n,a)==p['ciphertext']:
   count+=1
   for j,row in enumerate(tables):marg[j,np.arange(n),row]+=1
 assert count;return marg/count,count,tested

def main():
 clock('stage1_begin');rows=[];faults=[]
 # Pure byte pin assertions precede all generated cases.
 for x in read(R/'PINS1254.json')['pins']:
  assert (ROOT/x['path']).exists() and sha((ROOT/x['path']).read_bytes())==x['sha256']
 for i in range(10):
  lang='EN' if i<5 else 'FI';p,a=plant(lang,1254000001000+i,0,30);ap=G/'answers'/f'roundtrip{i}.json';write(ap,a);out,r=launch('roundtrip'+str(i),p,'base');assert out['status']=='SAT';assert out['keys'][0]['plaintext']==a['plaintext'];rows.append(r)
  if i==0:
   bad=[z[:] for z in p['ciphertext']];bad[0][0]=next(x for x in range(83) if x not in (bad[0][0],bad[0][1]));wrong=dict(p,ciphertext=bad)
   post=[];rs=model.banks(83,27)
   for text in a['plaintext']:
    deck=[a['q'].index(v) for v in range(83)];row=[]
    for x in text:
     deck=deck[1:]+deck[:1]
     for u,v in model.canonical_tape(a['T'][x]):deck[u],deck[v]=deck[v],deck[u]
     row.append(deck[rs[x]])
    post.append(row)
   for tag,packet in [('wrong_reset_card',wrong),('emit_after_move',dict(p,ciphertext=post))]:
    out,r=launch('fault_'+tag,packet,'base');assert out['status']=='UNSAT' and out['complete'];faults.append(r)
 dump('ROUNDTRIPS1254',dict(status='PASS',cases=10,characters=10270,rows=rows));dump('FAULTS1254',dict(status='PASS',cases=2,rows=faults))
 tiny=[]
 for i,(n,a) in enumerate([(6,2),(7,2),(6,3),(8,2)]):
  key=model.uniform_key(1254000002000+i,n,a);rng=random.Random(1254000002100+i);pt=[[rng.randrange(a) for _ in range(9+i)],[rng.randrange(a) for _ in range(8+i)]];p=dict(n=n,a=a,crib=pt,ciphertext=model.physical(pt,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=30,fold_words=True,engine='matrix',soft_seed=1254000002200+i,soft_iterations=60)
  exactm,count,tested=tiny_expected(p);out,r=launch('tiny'+str(i),p);assert out['status']=='SAT';approx=np.load(str(ROOT/r['output']['path'])+'.marginals.npy');u=list(range(1,a));tv=.5*abs(approx[u]-exactm[u]).sum(axis=2);rank=np.argmax(approx[u],axis=2);top=float(np.mean(np.take_along_axis(exactm[u],rank[:,:,None],axis=2)));tiny.append(dict(r,n=n,a=a,keys=count,keys_tested=tested,mean_row_TV=float(tv.mean()),max_row_TV=float(tv.max()),top1_exact_posterior_mass=top,certified=True));print('TINY',i,count,'TV',float(tv.mean()),flush=True)
 dump('TINY_MARGINALS1254',dict(status='PASS',interpretation='Exhaustive uniform legal-key posterior conditional on full text/q; relaxed real tables are surrogate MAP-like estimates, not calibrated posterior marginals. Nonzero gap is reported, not hidden.',rows=tiny))
 dec=[]
 for k in (1,2,4):
  for i,lang in enumerate(('EN','FI')):
   p,a=plant(lang,1254000003000+k*10+i,k,120);p.update(soft_iterations=60);out,r=launch(f'decimation_k{k}_{lang}',p);assert out['status']=='SAT',(k,lang,out['reason']);model.verify(p,out['keys'][0]);dec.append(dict(r,k=k,language=lang,decimation=out['decimation'],soft_iterations=out['soft']['iterations']))
 dump('DECIMATION_CONTROLS1254',dict(status='PASS',rows=dec));dump('CONTROLS1254',dict(status='PASS',roundtrips=10,characters=10270,faults=2,tiny_exhaustive=4,decimation_certified=len(dec),pins_unchanged=True));clock('stage1_complete');checkpoint('Stage1 exact controls and marginal gap')
if __name__=='__main__':main()
