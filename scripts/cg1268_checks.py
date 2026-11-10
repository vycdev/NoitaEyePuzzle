"""Complete reduced-deck solution sets and injected-fault checks for support SAT."""
from cg1268_exact import *
def main():
 clock('stage1_correctness_begin');assert read(R/'CONTROL_REPAIR1268.json')['legality_error']is False
 assert read(R/'STAGE0_CHECKS1268.json')['status']=='PASS'
 rows=[]
 specs=[(4,2,2,True),(5,2,3,False),(6,3,2,False),(7,2,6,True),(8,2,8,True)]
 for i,(n,a,s,long)in enumerate(specs):
  seed=1268000002000+i;rng=random.Random(seed);key=model.wide_key(seed,s,n,a)
  text=[[rng.randrange(a)for _ in range(12+i if long else 3)]for _ in range(2)]
  pools={str(j):list(range(n))for j in range(1,a)}
  if i==2:
   for j in range(1,a):
    true={r for r,v in enumerate(key['T'][j])if r!=v};pools[str(j)]=sorted(true|set(rng.sample([r for r in range(n)if r not in true],2)))
  p=dict(n=n,a=a,crib=text,ciphertext=model.physical(text,key['T'],key['q'],n,a),fixed_q=key['q'],fixed_actions={'0':key['T'][0]},cap=90,copies=[],support=s,candidate_supports=pools,enumerate_all=True)
  domains=[[list(range(n))]]
  for j in range(1,a):domains.append([list(v)for v in itertools.permutations(range(n))if model.wide_local(list(v),j,model.banks(n,a),s)and all(r in pools[str(j)]or r==v[r]for r in range(n))])
  brute={tuple(tuple(v)for v in T)for T in itertools.product(*domains)if model.physical(text,T,key['q'],n,a)==p['ciphertext']}
  op=G/'outputs'/f'exhaustive{i}.json';write(G/'inputs'/op.name,p);out=SupportWords(p,op).run()
  exact={tuple(tuple(v)for v in k['T'])for k in out['keys']}
  assert brute and out['complete'] and brute==exact,('SOLUTION_SET',i,len(brute),len(exact),out['reason'])
  rows.append(dict(n=n,a=a,support=s,domain_sizes=list(map(len,domains)),brute=len(brute),exact=len(exact),sets_match=True,seconds=out['seconds'],input=pin(G/'inputs'/op.name),output=pin(op)))
  dump('EXHAUSTIVE1268',dict(utc=utc(),status='PASS'if len(rows)==len(specs)else'RUNNING',rows=rows))
 clock('stage1_faults');seed=1268000002100;key=model.wide_key(seed,6);rng=random.Random(seed)
 text=[[rng.randrange(27)for _ in range(length)]for length in L];ct=model.physical(text,key['T'],key['q'])
 p=dict(crib=text,ciphertext=ct,fixed_q=key['q'],fixed_actions={str(j):v for j,v in enumerate(key['T'])},cap=30,copies=[],support=6)
 corrupted=[r[:]for r in ct];corrupted[0][0]=next(v for v in range(83)if v not in corrupted[0][:2])
 post=[]
 for textrow in text:
  deck=[key['q'].index(v)for v in range(83)];row=[]
  for x in textrow:
   deck=deck[1:]+deck[:1]
   for u,v in model.canonical_tape(key['T'][x]):deck[u],deck[v]=deck[v],deck[u]
   row.append(deck[model.banks()[x]])
  post.append(row)
 faults=[]
 for label,ct2 in (('reset',corrupted),('timing',post)):
  pp=dict(p,ciphertext=ct2);op=G/'outputs'/('fault_'+label+'.json');write(G/'inputs'/op.name,pp)
  out=SupportWords(pp,op).run();assert out['status']=='UNSAT'and not out['keys']
  faults.append(dict(label=label,status=out['status'],reason=out['reason'],seconds=out['seconds']))
 dump('FAULTS1268',dict(status='PASS',rows=faults))
 dump('BACKEND_CHECKS1268',dict(status='PASS',utc=utc(),finite_sets=len(rows),faults=len(faults),elapsed=clock('stage1_correctness_complete')))
 print('BACKEND_CHECKS_PASS',flush=True)
if __name__=='__main__':main()
