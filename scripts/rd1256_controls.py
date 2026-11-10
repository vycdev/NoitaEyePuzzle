"""Required legal converter checks before fresh production plants."""
from rd1256_solver import *

def exhaustive_check(i,n,a):
 rng=random.Random(1256000002000+i);key=model.uniform_key(1256000002100+i,n,a);text=[[rng.randrange(a) for _ in range(19+i)],[rng.randrange(a) for _ in range(23+i)]];p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=60,copies=[]);rs=model.banks(n,a);domains=[];rounded=[];score_checks=[]
 for j in range(a):
  raw=np.random.default_rng(1256000002200+i*10+j).uniform(.001,1,(n,n));prob=raw/raw.sum(axis=1,keepdims=True);domain=[]
  for perm in itertools.permutations(range(n)):
   T=[list(range(n)) for _ in range(a)];T[j]=list(perm)
   if model.legal(T,n,a,2):domain.append(list(perm))
  got,m=candidates(prob,j,rs,limit=None,exhaustive=True);assert {tuple(z['row']) for z in got}=={tuple(z) for z in domain},(n,a,j)
  scores=[float(np.log(prob[np.arange(n),row]).sum()) for row in domain];assert abs(got[0]['score']-max(scores))<1e-10
  domains.append(domain);rounded.append([z['row'] for z in got]);score_checks.append(dict(letter=j,moves=len(domain),best_score_matches=True))
 brute=set();certified=set();tested=0
 for T in itertools.product(*domains):
  tested+=1
  if model.physical(text,T,key['q'],n,a)==p['ciphertext']:brute.add(tuple(tuple(z) for z in T))
 for T in itertools.product(*rounded):
  if replay(p,list(T)):certified.add(tuple(tuple(z) for z in T))
 assert brute==certified and brute
 return dict(n=n,a=a,brute_keys=len(brute),converter_certificates=len(certified),exact_sets_equal=True,tuples_tested=tested,score_checks=score_checks)

def main():
 clock('stage1_begin');rows=[];faults=[]
 for x in read(R/'PINS1256.json')['pins']:assert sha((ROOT/x['path']).read_bytes())==x['sha256']
 for i in range(10):
  p,a=plant('EN' if i<5 else 'FI',1256000001000+i,0,30);write(G/'answers'/f'roundtrip{i}.json',a);out,r=launch(f'roundtrip{i}',p);assert out['status']=='SAT';model.verify(p,out['keys'][0]);rows.append(r)
  if i==0:
   bad=[z[:] for z in p['ciphertext']];bad[0][0]=next(x for x in range(83) if x not in (bad[0][0],bad[0][1]));rs=model.banks(83,27);post=[]
   for text in a['plaintext']:
    deck=[a['q'].index(v) for v in range(83)];row=[]
    for x in text:
     deck=deck[1:]+deck[:1]
     for u,v in model.canonical_tape(a['T'][x]):deck[u],deck[v]=deck[v],deck[u]
     row.append(deck[rs[x]])
    post.append(row)
   for tag,ct in [('reset_fault',bad),('timing_fault',post)]:
    o,r=launch(tag,dict(p,ciphertext=ct));assert o['status']=='UNSAT' and not o['keys'];faults.append(r)
 dump('ROUNDTRIPS1256',dict(status='PASS',cases=10,characters=10270,rows=rows));dump('FAULTS1256',dict(status='PASS',cases=2,rows=faults))
 tiny=[]
 for i,(n,a) in enumerate(((6,2),(7,2),(8,2),(6,3))):
  clock('tiny_'+str(i));d=exhaustive_check(i,n,a);tiny.append(d);print('TINY PASS',d,flush=True)
 dump('EXHAUSTIVE1256',dict(status='PASS',rows=tiny))
 dec=[]
 for k in (1,2,4,8):
  for i,lang in enumerate(('EN','FI')):
   p,a=plant(lang,1256000003000+k*10+i,k,600);write(G/'answers'/f'control_k{k}_{lang}.json',a);out,r=launch(f'control_k{k}_{lang}',p);assert out['status']=='SAT',(k,lang,out.get('reason'));model.verify(p,out['keys'][0]);dec.append(dict(r,k=k,language=lang,certified=True,conversion_stage=out.get('rounding',{}).get('stage'),soft_seconds=out.get('soft',{}).get('seconds')));dump('LADDER_CONTROLS1256',dict(status='RUNNING',rows=dec))
 dump('LADDER_CONTROLS1256',dict(status='PASS',rows=dec));dump('CONTROLS1256',dict(status='PASS',known_roundtrips=10,characters=10270,rejected_faults=2,exhaustive_sets=4,k1_2_4_8_certified=len(dec),pins_unchanged=True));clock('stage1_complete');checkpoint('Stage1 legal converter correctness checks pass')
if __name__=='__main__':main()
