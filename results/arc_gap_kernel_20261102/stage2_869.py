print('869_STAGE2_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *
from codec869 import *
from kernel869 import *
from ortools.sat.python import cp_model
from scipy.stats import beta
LIB=C.CDLL(str(G/'native869.dylib'))
PI=C.POINTER(C.c_int);PD=C.POINTER(C.c_double)
LIB.mass869.argtypes=[C.c_int,C.c_int,C.c_uint64,PI,PD,PD,PI]
LIB.heur869.argtypes=[C.c_int]*5+[C.c_uint64,PI,PD,PD]
LIB.redraw869.argtypes=[PI,C.c_int,C.c_int,C.c_int,C.c_int,PD]

def cp(A):
 m=cp_model.CpModel();x=[m.new_bool_var('b'+str(i))for i in range(83)];m.add(sum(x)==A);m.add(x[0]==1)
 for i in range(83):m.add(x[i]+x[(i+1)%83]<=1)
 counts={}
 for d in [2,3,4,9]:
  z=[]
  for p in range(83):
   y=m.new_bool_var(f'e{d}_{p}');m.add(y<=x[p]);m.add(y<=x[(p+d)%83]);m.add(y>=x[p]+x[(p+d)%83]-1);z.append(y)
  counts[d]=sum(z)
 m.add(counts[2]>=math.ceil(2*A*A/1009));m.add(counts[2]<=math.floor(8*A*A/1009));m.add(counts[3]>=math.ceil(3*A*A/1000));m.add(counts[3]<=math.floor(15*A*A/1000));m.add(counts[4]>=math.ceil(18*A*A/991));m.add(counts[4]<=math.floor(34*A*A/991))
 s=cp_model.CpSolver();s.parameters.max_time_in_seconds=30;s.parameters.num_search_workers=1;status=s.solve(m)
 return dict(A=A,status=s.status_name(status),bank=[p for p in range(83)if s.value(x[p])]if status in [cp_model.FEASIBLE,cp_model.OPTIMAL]else None,scope='Exact independent bank geometry with no swaps. x0=1 removes cyclic symmetry only here. No impossibility inference for supported-swap machines.')

def native_spec(bank,sx,sy,spread):
 v=(C.c_double*12)();LIB.redraw869((C.c_int*len(bank))(*bank),len(bank),sx,sy,int(spread),v);return np.array(v)[1:]*OPP

def run():
 clock('stage2_before',target=dict(gap2=[2,8],gap3=[3,15],gap4=[18,34]),post_hoc='Gap2, gap4, gap9 and all optimisation targets were exposed before this study.');stage_start=time.monotonic();cps=[cp(A)for A in [27,30]];write(D/'CP_GEOMETRY.json',dict(results=cps));checkpoint('stage2_cp_complete')
 masses=[]
 for A in [27,30]:
  c=(C.c_int*4)();lo=(C.c_double*3)();hi=(C.c_double*3)();front=(C.c_int*100)();n=1000000
  LIB.mass869(A,n,seed('prior-mass',A),c,lo,hi,front);k=c[0];low=float(beta.ppf(.025,k,n-k+1))if k else 0.;high=float(beta.ppf(.975,k+1,n-k))if k<n else 1.
  masses.append(dict(A=A,n=n,hits=k,p=k/n,bits=-math.log2(k/n)if k else None,exact95=[low,high],bits95=[-math.log2(high),-math.log2(low)if low else None],counts=list(c),min=list(lo),max=list(hi),gap4_histogram=list(front),scope='Uniform independent bank law; fresh-redraw kernel screening approximation, not exact FIFO3 fixed-key probability. Error validation is separate.'))
  checkpoint('stage2_mass_A'+str(A),n=n,hits=k)
 write(D/'PRIOR_MASS_PROXY.json',dict(results=masses))
 candidates=[];trades=[]
 for A in [27,30]:
  for sx,sy,spread in [(6,6,0),(8,8,0),(14,13,0),(20,20,0),(A,83-A,0),(14,13,1),(20,20,1)]:
   b=(C.c_int*A)();v=(C.c_double*12)();f=(C.c_double*51)();LIB.heur869(A,sx,sy,spread,120000,seed('heur',A,sx,sy,spread),b,v,f)
   gaps=np.array(v)[1:]*OPP;z=dict(A=A,kind='optimiser',bank=list(b),sx=sx,sy=sy,support='spread'if spread else'first',redraw_spectrum=gaps.tolist(),proxy_region=region(gaps));candidates.append(z);trades.append(dict(A=A,sx=sx,sy=sy,spread=spread,lowest_gap2_by_gap4_floor=[v if v<1e99 else None for v in f]));clock('stage2_heur',**{k:z[k]for k in ['A','sx','sy','support','proxy_region']},spectrum=gaps[:3].tolist())
  # Simple natural menus; no target-selected key/action matching.
  natural=[]
  for h in range(2,83):
   b=sorted({(h*j)%83 for j in range(A)})
   if len(b)==A and not set(b)&{(p+1)%83 for p in b}:natural.append(('arithmetic_chain_'+str(h),b))
  for n in [2,3,4,5,6,10,20]:
   for start in range(4):
    b=[]
    for block in range(83):
     for j in range(n):
      p=(start+block*(4*n+3)+4*j)%83
      if p not in b and not any((p-q)%83 in [1,82]for q in b):b.append(p)
      if len(b)==A:break
     if len(b)==A:break
    if len(b)==A:natural.append((f'union_step4_runs_n{n}_start{start}',sorted(b)))
  # Quadratic/power-residue greedy independent subsets, complete finite menu.
  for power in [2,3,4,5,6,8,10]:
   vals=sorted({pow(i,power,83)for i in range(1,83)});b=[]
   for p in vals+list(range(83)):
    if p not in b and not any((p-q)%83 in[1,82]for q in b):b.append(p)
    if len(b)==A:break
   if len(b)==A:natural.append(('power_residue_greedy_'+str(power),sorted(b)))
  # Difference-set-like greedy: minimise multiplicity of differences, independent sites.
  b=[0]
  while len(b)<A:
   choices=[p for p in range(83)if p not in b and not any((p-q)%83 in[1,82]for q in b)]
   if not choices:break
   def score(p):
    c=collections.Counter((x-y)%83 for x in b+[p]for y in b+[p]if x!=y);return sum(v*v for v in c.values()),p
   b.append(min(choices,key=score))
  if len(b)==A:natural.append(('difference_multiplicity_greedy',sorted(b)))
  for name,b in natural:
   gaps=native_spec(b,14,13,False);candidates.append(dict(A=A,kind=name,bank=b,sx=14,sy=13,support='first',redraw_spectrum=gaps.tolist(),proxy_region=region(gaps)))
 write(D/'SEARCH_PROXY.json',dict(candidates=candidates,tradeoffs=trades,cp=cps,heuristic_iterations_per_setting=120000,scope='No proof of global optimality; all returned banks are independent. Step s!=0 is a coordinate conjugacy when bank/support rotate together.'))
 # Validate approximation on 256 unselected banks, independently sampled finite keys.
 errors=[];classify=[]
 for i in range(256):
  A=27 if i%2==0 else 30;k=make_key(seed('error-key',i),A);exact=probability(k)[1:]*OPP;proxy=redraw(k['read'],k['sx'],k['sy'])[1:]*OPP;errors.append(exact-proxy);classify.append([region(exact),region(proxy)])
 e=np.asarray(errors);write(D/'REDRAW_ERROR.json',dict(n=256,mean_error=e.mean(axis=0).tolist(),rmse=np.sqrt((e*e).mean(axis=0)).tolist(),max_absolute=np.abs(e).max(axis=0).tolist(),region_confusion=collections.Counter(str(x)for x in classify),scope='Measured finite validation error only. Not a uniform bound or exact bank-conditional prior mass. Gap2 prior mean is exact; individual finite-letter keys fluctuate around it.'))
 # Exact fixed-key spectra for the best proxy candidates, including d/r changes.
 chosen=[]
 for A in [27,30]:
  ca=[c for c in candidates if c['A']==A]
  def objective(c):
   a,b,c4=c['redraw_spectrum'][:3];return max(0,a-8)**2+max(0,2-a)**2+max(0,b-15)**2+max(0,3-b)**2+max(0,18-c4)**2+max(0,c4-34)**2
  ca=sorted(ca,key=objective)[:10]
  for z in ca:
   for d,r in [(3,1),(4,1),(6,1),(1,1),(3,0),(3,2),(3,4)]:
    spec=dict(kind='fixed',banks={str(A):z['bank']},sx=z['sx'],sy=z['sy'],support=z['support'],d=d,r=r,step=1)
    vv=[]
    for i in range(8):vv.append(probability(make_key(seed('candidate-exact',A,z['kind'],z['sx'],z['sy'],z['support'],d,r,i),A,'I_BANK',spec))[1:]*OPP)
    mm=np.mean(vv,axis=0);chosen.append(dict(A=A,kind=z['kind'],spec=spec,mean_exact_spectrum=mm.tolist(),mean_region=region(mm),fixed_keys=8))
 write(D/'EXACT_CANDIDATES.json',dict(candidates=chosen))
 winners=[]
 for A in [27,30]:
  zz=[z for z in chosen if z['A']==A and z['mean_region']]
  winners.append(min(zz,key=lambda z:sum((a-b)**2 for a,b in zip(z['mean_exact_spectrum'][:3],[5,9,26])))if zz else None)
 write(D/'FEASIBILITY.json',dict(winners=winners,label='FOUND'if all(winners)else'NO_BANK_FOUND',seconds=time.monotonic()-stage_start))
 checkpoint('stage2_complete',label='FOUND'if all(winners)else'NO_BANK_FOUND',seconds=time.monotonic()-stage_start)
if __name__=='__main__':run()
