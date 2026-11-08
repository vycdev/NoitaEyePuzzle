"""Exhaustive miniature legality, independently proved faults and full-key checks."""
from m103_1187_solver import *
from m103_1187_cp import cp_native

def brute(sp):
 good=[];M=sp['M'];A=sp['A']
 for q in itertools.permutations(range(M)):
  if any(not((sp.get('domains',[(1<<M)-1]*M)[g]>>x)&1) for g,x in enumerate(q)):continue
  valid=True
  for seg in sp['segments']:
   states={0}
   for g,c,a0 in seg:
    states={sp['N'][s][a] for s in states for a in range(A) if (a0<0 or a==a0) and sp['charts'][c][sp['T'][s][a]]==q[g]}
   if not states:valid=False;break
  if valid:good.append(q)
 return good

def run():
 rng=random.Random(1187000800);rows=[]
 for i in range(48):
  M=3+i%3;A=2;S=1+i%4;sp=dict(M=M,A=A,T=[rng.sample(range(M),A) for _ in range(S)],N=[[rng.randrange(S) for _ in range(A)] for _ in range(S)],charts=[list(range(M)),rng.sample(range(M),M)],segments=[[[rng.randrange(M),rng.randrange(2),rng.randrange(A) if rng.random()<.15 else -1] for _ in range(4+i%4)] for _ in range(1+i%2)])
  good=brute(sp);n=native(sp,2,'controlnative'+str(i));c=cp_native(sp,2,'controlcp'+str(i));want='SAT' if good else 'UNSAT'
  assert n['status']==c['status']==want
  if n['status']=='SAT':assert tuple(n['q']) in good and tuple(c['q']) in good
  rows.append(dict(case=i,legal_keys=len(good),native=n['status'],cp=c['status'],agreement=True))
 fault=dict(M=3,A=1,T=[[0]],N=[[0]],charts=[list(range(3))],segments=[[[0,0,-1],[1,0,-1]]])
 faults=[]
 for kind in ('injectivity','chart_reset'):
  sp=fault if kind=='injectivity' else dict(M=3,A=1,T=[[0]],N=[[0]],charts=[list(range(3)),[1,0,2]],segments=[[[0,0,-1]],[[0,1,-1]]])
  assert not brute(sp)
  n=native(sp,2,'fault'+kind);c=cp_native(sp,2,'faultcp'+kind);assert n['status']==c['status']=='UNSAT'
  faults.append(dict(kind=kind,status='UNSAT',exhaustive_premise=True,proof='Two distinct glyphs forced tocoordinate0 violateinjectivity' if kind=='injectivity' else 'Oneglyphatresetforced tocoordinates0and1'))
 mutant=native(fault|dict(inject=False),2,'injectmutant');assert mutant['status']=='SAT'
 full=[]
 for j,name in enumerate(DESIGNS):
  rng=random.Random(1187090000+j);pt=[[rng.randrange(27) for _ in range(n)] for n in L];key=key_draw(name,1187090000+j);ct=encode(name,key,pt);assert ct==physical(name,key,pt)
  rr=solve(name,ct,5,'supplied_'+name,key=key);assert rr['status']=='SAT' and rr['witnesses'][0]['plaintext']==pt
  p=G/f'outputs/supplied_{name}.json';write(p,dict(name=name,ciphertext=ct,result=rr));full.append(dict(name=name,correct=1027,output=pin(p)))
 write(R/'CONTROLS1187.json',dict(status='PASS',reduced_cases=rows,two_proved_faults=faults,no_injectivity_mutant_caught=True,supplied_key=full,scope='Complete reduced legal naming sets; generic backend correctness. Unknown naming performance unproved.'))
if __name__=='__main__':run()
