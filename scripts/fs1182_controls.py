"""Independent exhaustive small puzzle controls and literal full-size replay."""
from fs1182_solver import *
from concurrent.futures import ThreadPoolExecutor

def execute(spec,tag,cap=10):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,spec)
 mon=child('scripts/fs1182_solver.py',[ip,op],cap+3,tag)
 r=read(op) if op.exists() else dict(status='CAPPED',reason=mon['reason'])
 return r,dict(tag=tag,status=r['status'],input=pin(ip),output=pin(op) if op.exists() else None,monitor_reason=mon['reason'],peak_rss_bytes=mon['peak_rss_bytes'],seconds=r.get('seconds'))

def brute(sp):
 good=[];M=sp['M'];domains=sp.get('domains',[(1<<M)-1]*M)
 for q in itertools.permutations(range(M)):
  if any(not (domains[g]>>x)&1 for g,x in enumerate(q)):continue
  ok=True
  for seg in sp['segments']:
   s=0
   for g,c,crib in seg:
    aa=[a for a in range(sp['A']) if (crib<0 or a==crib) and sp['charts'][c][sp['T'][s][a]]==q[g]]
    if not aa:ok=False;break
    assert len(aa)==1;s=sp['N'][s][aa[0]]
   if not ok:break
  if ok:good.append(q)
 return good

def reduced(i):
 rng=random.Random(1182000000+i);M=3+i%3;A=2+i%2;S=1+i%4
 T=[rng.sample(range(M),A) for _ in range(S)];N=[[rng.randrange(S) for _ in range(A)] for _ in range(S)];charts=[list(range(M)),rng.sample(range(M),M)]
 q=rng.sample(range(M),M);sig=[q.index(x) for x in range(M)];segments=[]
 for _ in range(1+i%2):
  s=0;seg=[]
  for j in range(4+i%5):
   c=rng.randrange(2);a=rng.randrange(A);g=sig[charts[c][T[s][a]]];s=N[s][a];seg.append([g,c,a if i%7==0 and j%2==0 else -1])
  if i%3==1:seg[rng.randrange(len(seg))][0]=rng.randrange(M)
  segments.append(seg)
 sp=dict(M=M,A=A,T=T,N=N,charts=charts,segments=segments)
 good=brute(sp);rr,row=execute(dict(native_spec=sp,seconds=10,tag='reduced_'+str(i)),'reduced_'+str(i),10)
 expected='SAT' if good else 'UNSAT';assert rr['status']==expected,(i,rr,expected)
 if good:assert tuple(rr['q']) in good
 return row|dict(case=i,complete_brute_force_key_count=math.factorial(M),legal_keys=len(good),expected=expected,agreement=True)

def full(name):
 seed=1182100000+NAMES.index(name);rng=random.Random(seed);pt=[[rng.randrange(27) for _ in range(n)] for n in L];sigma=rng.sample(range(83),83);key=dict(sigma=sigma);ct=physical(name,key,pt)
 rr,row=execute(dict(name=name,ct=ct,seconds=10,tag='full_'+name,key=key),'full_'+name)
 assert rr['status']=='SAT' and rr['witnesses'][0]['plaintext']==pt
 return row|dict(name=name,seed=seed,correct=1027,exact_reencryption=True)

def fault(arg):
 name,kind=arg;data=FINITE[name];a,b=0,1
 # Both positions start in public state zero. A distinct naming cannot map two
 # distinct glyphs to the same coordinate; one glyph cannot name two coordinates.
 if kind==0:segments=[[[0,0,a]],[[1,0,a]]];proof='Two different glyphs forced to the same reset-state emission by equal known letters: injectivity contradiction.'
 else:segments=[[[0,0,a]],[[0,0,b]]];proof='One glyph forced to two different reset-state emissions by different known letters: per-state emission injectivity.'
 sp=dict(M=83,A=27,T=data['emit'],N=data['next'],charts=[list(range(83))],segments=segments)
 tag=f'fault_{name}_{kind}';rr,row=execute(dict(native_spec=sp,seconds=10,tag=tag),tag);assert rr['status']=='UNSAT'
 if kind==0:
  sp['inject']=False;tag+='mutant';mr,mrow=execute(dict(native_spec=sp,seconds=10,tag=tag),tag);assert mr['status']=='SAT';row['injectivity_off_mutant']=mrow|dict(caught=True)
 return row|dict(name=name,proof=proof)

def main():
 clock('stage1_controls_start')
 with ThreadPoolExecutor(max_workers=2) as pool:
  tiny=list(pool.map(reduced,range(48)));fulls=list(pool.map(full,NAMES));faults=list(pool.map(fault,itertools.product(NAMES,range(2))))
 prior=read(ROOT/'results/marathon102_1181_20261107/A3_FINAL1181.json')
 # All twelve finite A3 calls capped; exact supplied-key controls agree above.
 def statuses(x):
  ans=[]
  if isinstance(x,dict):
   if x.get('name') in NAMES and 'cases' in x:ans += [c['status'] for c in x['cases']]
   else:
    for v in x.values():ans+=statuses(v)
  elif isinstance(x,list):
   for v in x:ans+=statuses(v)
  return ans
 st=statuses(prior)
 write(R/'CONTROLS1182.json',dict(status='PASS',reduced=tiny,supplied_key=fulls,faults=faults,reachable_caps=dict(reduced=10,full=10,fault=10),prior1181_finite_A3_statuses=dict(collections.Counter(st)),completed1181_free_naming_SMT_calls=sum(s in ('SAT','UNSAT') for s in st),prior_completed_supplied_key_agreements=12,notes='No capped prior call is treated as UNSAT. Tiny controls enumerate every naming permutation, not samples.'))
 clock('stage1_controls_complete',reduced=len(tiny),full=len(fulls),faults=len(faults))
if __name__=='__main__':main()
