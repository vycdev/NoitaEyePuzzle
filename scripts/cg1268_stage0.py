"""Pinned repair qualification using synthetic keys and already graded tables."""
from cg1268_puzzle import *
from cg1268_solver import candidates,replay,MatrixWords
from cg1268_legality import feasible,select_support,allowed_for,brute_feasible
import numpy as np

def main():
 clock('stage0_checks')
 rounds=[]
 for i in range(10):
  width=(4,5,6,8,12)[i%5];seed=1268000001000+i
  key=model.wide_key(seed,width);rng=random.Random(seed)
  text=[[rng.randrange(27) for _ in range(length)]for length in L]
  p=dict(crib=text,ciphertext=model.physical(text,key['T'],key['q']),support=width,copies=[])
  assert model.verify(p,dict(key,plaintext=text))
  rounds.append(dict(seed=seed,support=width,characters=sum(map(len,text)),physical_pull_decode=True))
 dump('ROUNDTRIPS1268',dict(status='PASS',count=10,characters=10270,rows=rounds))
 finite=[]
 for i,(n,s)in enumerate(((4,2),(7,6),(8,8))):
  rng=random.Random(1265000002000+i);key=model.wide_key(1265000002100+i,s,n,2)
  text=[[rng.randrange(2)for _ in range(12+i)]for _ in range(2)]
  p=dict(n=n,a=2,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,2),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=90,copies=[],support=s,fold_words=True)
  z=np.load(ROOT/f'generated/sp1265/outputs/tiny{i}.fitted.npy')
  domains=[];converted=[]
  for j in range(2):
   d=[list(v)for v in itertools.permutations(range(n))if model.wide_local(list(v),j,model.banks(n,2),s)]
   got,_=candidates(z[j],j,model.banks(n,2),limit=None,exhaustive=True,support=s)
   assert {tuple(v)for v in d}=={tuple(x['row'])for x in got}
   domains.append(d);converted.append([x['row']for x in got])
  brute={tuple(tuple(v)for v in T)for T in itertools.product(*domains)if model.physical(text,T,key['q'],n,2)==p['ciphertext']}
  exact={tuple(tuple(v)for v in T)for T in itertools.product(*converted)if replay(p,T)}
  old=read(ROOT/f'generated/sp1265/outputs/tiny{i}.json')
  assert old['complete'] and brute==exact=={tuple(tuple(v)for v in k['T'])for k in old['keys']}
  finite.append(dict(n=n,support=s,brute=len(brute),converter=len(exact),old_exact=len(old['keys']),sets_match=True,fitted_table=pin(ROOT/f'generated/sp1265/outputs/tiny{i}.fitted.npy')))
 dump('FINITE_REPAIR1268',dict(status='PASS',rows=finite))
 certs=[]
 for tag in ('width6_plant0_EN','width6_plant1_FI'):
  ip=ROOT/f'generated/sp1265/inputs/{tag}.json';op=ROOT/f'generated/sp1265/outputs/{tag}.json'
  p=read(ip);out=read(op);assert out['keys']
  for key in out['keys']:model.verify(p,key)
  certs.append(dict(tag=tag,input=pin(ip),output=pin(op),certificates=len(out['keys']),characters=sum(map(len,p['crib']))))
 dump('OLD_CERTIFICATES1268',dict(status='PASS',count=2,rows=certs))
 legal=[]
 for n,a,s in ((4,2,2),(8,4,4),(12,6,6)):
  for j in sorted({1,a-1}):
   allowed,_=allowed_for(n,a,j);domains=[]
   for pool in itertools.combinations(range(n),s):
    bf=brute_feasible(pool,allowed);assert feasible(pool,allowed)==bf
    if bf:domains.append(pool)
   scores=np.random.default_rng(1268000040000+n+j).normal(size=n)
   chosen,meta=select_support(scores,allowed,s)
   assert abs(sum(scores[r]for r in chosen)-max(sum(scores[r]for r in q)for q in domains))<1e-10
   legal.append(dict(n=n,a=a,s=s,j=j,support_sets=math.comb(n,s),score_optimal=True))
 dump('SELECTOR1268',dict(status='PASS',rows=legal,total_support_sets=sum(r['support_sets']for r in legal)))
 dump('STAGE0_CHECKS1268',dict(utc=utc(),elapsed=clock('stage0_checks_complete'),status='PASS',roundtrips=10,finite_sets=3,old_certificates=2,selector_support_domains=sum(r['support_sets']for r in legal)))
 print('STAGE0_CHECKS_PASS',flush=True)
if __name__=='__main__':main()
