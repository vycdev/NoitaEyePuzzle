"""A finite contradiction-growth witness, without planted answers in the solver."""
from cp1288_growth import *
def main():
 clock('stage2_growth_precheck');assert not read(R/'CURVE.json')['skip_growth']
 n=12;a=2;s=2;rng=random.Random(1288000003000);q=list(range(n));rng.shuffle(q)
 T=[list(range(n)),list(range(n))];T[1][10],T[1][11]=11,10
 text=[[rng.randrange(a)for _ in range(50)]for _ in range(2)]
 from cp1288_puzzle import independent_encode
 p=dict(n=n,a=a,support=s,crib=text,ciphertext=independent_encode(text,T,q,n,a),fixed_q=q,fixed_actions={'0':T[0]},copies=[],cap=120)
 z=np.full((a,n,n),.001)
 for j in range(a):
  for r in range(n):z[j,r,r]=.1 if r<10 else .9
 path=G/'inputs/growth_precheck.npy';np.save(path,z);p['diagnostic_marginals']=str(path)
 ip=G/'inputs/growth_precheck.json';op=G/'outputs/growth_precheck.json';write(ip,p);out=solve(p,op)
 assert out['status']=='SAT'and out['keys']and len(out['rounds'])>=2
 assert any(rr.get('released')for rr in out['rounds'])
 for key in out['keys']:verify(p,key)
 proof_checks=0
 for rr in out['rounds']:
  if rr['status']!='UNSAT':continue
  cut=set(map(tuple,rr['proved_cut']))
  for u,v in itertools.combinations(range(n),2):
   row=list(range(n));row[u],row[v]=v,u
   if not model.wide_local(row,1,model.banks(n,a),s):continue
   if any(row[c]!=c for j,c in cut):continue
   assert independent_encode(text,[T[0],row],q,n,a)!=p['ciphertext'],'INVALID_PROVENANCE_CUT'
   proof_checks+=1
 finite=[]
 for i in range(16):
  nn=5;aa=2;ss=2;seed=1288000004000+i;rrng=random.Random(seed);kk=model.wide_key(seed,ss,nn,aa)
  tt=[[rrng.randrange(aa)for _ in range(7)]for _ in range(2)];pool=sorted(rrng.sample(range(nn),2+i%3))
  pp=dict(n=nn,a=aa,support=ss,crib=tt,ciphertext=independent_encode(tt,kk['T'],kk['q'],nn,aa),fixed_q=kk['q'],fixed_actions={'0':kk['T'][0]},copies=[],cap=30,candidate_supports={'1':pool})
  oo=G/'outputs'/f'provenance{i}.json';write(G/'inputs'/oo.name,pp);os.environ['TC1245_CASE_STARTED_MONO']=str(time.monotonic());backend=EdgeSupportWords(pp,oo);result=backend.run()
  if result['status']=='UNSAT':
   explanation=backend.explanation
   cut={(b//nn,b%nn)for b in bits(explanation)}if explanation is not None else {(1,c)for c in range(nn)if c not in pool}
   checked=0
   for u,v in itertools.combinations(range(nn),2):
    row=list(range(nn));row[u],row[v]=v,u
    if not model.wide_local(row,1,model.banks(nn,aa),ss):continue
    if any(row[c]!=c for j,c in cut):continue
    assert independent_encode(tt,[kk['T'][0],row],kk['q'],nn,aa)!=pp['ciphertext'],'INVALID_FINITE_CUT'
    checked+=1
   finite.append(dict(index=i,status='UNSAT',cut_size=len(cut),legal_completions_checked=checked,provenance=explanation is not None))
  else:
   assert result['keys']
   for key in result['keys']:verify(pp,key)
   finite.append(dict(index=i,status='SAT',verified=True))
 dump('GROWTH_PRECHECK',dict(status='PASS',rounds=len(out['rounds']),released=[rr.get('released',[])for rr in out['rounds']],seconds=out['seconds'],input=pin(ip),output=pin(op),growth_cut_completions_checked=proof_checks,finite=finite))
if __name__=='__main__':main()
