"""Rebuild gates before any TCPOOL development experiment."""
from cp1288_exact import *
from cp1288_puzzle import verify,independent_encode
def main():
 clock('stage0_begin');started=time.monotonic();rows=[]
 for i in range(3):
  seed=1288000001000+i;rng=random.Random(seed);key=model.wide_key(seed,6)
  text=[[rng.randrange(27)for _ in range(length)]for length in L]
  p=dict(crib=text,ciphertext=independent_encode(text,key['T'],key['q']),support=6,copies=[],fixed_key=key,cap=90)
  op=G/'outputs'/f'roundtrip{i}.json';write(G/'inputs'/op.name,p);out=SupportWords(p,op).run()
  assert out['status']=='SAT'and len(out['keys'])==1
  for k in out['keys']:verify(p,k)
  rows.append(dict(seed=seed,characters=1027,seconds=out['seconds'],output=pin(op)))
 dump('ROUNDTRIPS',dict(status='PASS',rows=rows,characters=3081))
 n=5;a=2;s=3;seed=1268000002001;rng=random.Random(seed);key=model.wide_key(seed,s,n,a)
 text=[[rng.randrange(a)for _ in range(3)]for _ in range(2)]
 p=dict(n=n,a=a,crib=text,ciphertext=independent_encode(text,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=90,copies=[],support=s,candidate_supports={'1':list(range(n))},enumerate_all=True)
 domains=[list(v)for v in itertools.permutations(range(n))if model.wide_local(list(v),1,model.banks(n,a),s)]
 brute={tuple(v)for v in domains if independent_encode(text,[list(range(n)),v],key['q'],n,a)==p['ciphertext']}
 op=G/'outputs/exhaustive.json';write(G/'inputs'/op.name,p);out=SupportWords(p,op).run()
 exact={tuple(k['T'][1])for k in out['keys']}
 assert brute and out['complete']and brute==exact
 dump('EXHAUSTIVE',dict(status='PASS',n=n,a=a,support=s,domain=len(domains),brute=len(brute),exact=len(exact),seconds=out['seconds']))
 fault=read(G/'inputs/roundtrip0.json');fault['ciphertext'][0][0]=(fault['ciphertext'][0][0]+1)%83
 op=G/'outputs/fault.json';write(G/'inputs'/op.name,fault);out=SupportWords(fault,op).run()
 assert out['status']=='UNSAT'and not out['keys'];dump('FAULT',dict(status='PASS',reason=out['reason']))
 old=ROOT/'generated/sp1265/inputs/diag_wf1261_s6_EN_m8.json';p=read(old);p['cap']=600
 op=G/'outputs/superset_replay.json';write(G/'inputs'/op.name,p);out=SupportWords(p,op).run()
 assert out['status']=='SAT'and out['keys']
 for k in out['keys']:verify(p,k)
 dump('SUPERSET_REPLAY',dict(status='PASS',seconds=out['seconds'],input=pin(old),output=pin(op),progress=out['progress']))
 assert time.monotonic()-started<1500
 dump('STAGE0',dict(status='PASS',utc=utc(),elapsed=clock('stage0_complete'),stage_seconds=time.monotonic()-started,roundtrips=3,exhaustive_sets=1,faults=1,superset_certificates=1))
 checkpoint('Stage0 pinned round trips, finite solution set, fault and superset certificate pass')
if __name__=='__main__':main()
