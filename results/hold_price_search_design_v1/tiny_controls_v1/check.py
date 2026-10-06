from __future__ import annotations
import hashlib, importlib.util, json, random
from fractions import Fraction
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
GROUP=ROOT/'scripts/hold_length_group_bound.py'
OLD=ROOT/'scripts/hold_occupant_bound.py'
CORE=ROOT/'scripts/hold_priced_bound_v3.py'
SEARCH=ROOT/'results/hold_price_search_design_v1/attempt_05/run_search.py'
HASHES={
'group':'3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29',
'old':'beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0',
'core':'73b321e26061e254dc4aaf98d202527c696b8f29efa602c75a696bfba7b53dc9',
'search':'9e219c134a0648f8df3cdff51a00f85f3a014b43e8664582fc9fd8bbc7cadf59'}
def load(path,name,want):
 raw=path.read_bytes()
 got=hashlib.sha256(raw).hexdigest()
 if got!=want: raise ValueError(f'hash mismatch {path}: {got}')
 spec=importlib.util.spec_from_file_location(name,path); mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
def dual(groups,n,k,light,prices_half):
 width=1<<k; full=width-1; u=len(light)
 descending=sorted(prices_half,reverse=True)
 prefix=[0]
 for v in descending: prefix.append(prefix[-1]+v)
 dp={(0,0):0}
 for L in range(1,n+1):
  nxt=dict(dp)
  for (covered,used),value in dp.items():
   available=full^used
   sub=available
   while True:
    for copies in range(1,(n-covered)//L+1):
     m=copies*L-sub.bit_count()
     if 0<=m<=u:
      floor=groups[L][copies][sub]
      if floor is not None:
       state=(covered+L*copies,used|sub); total=value+2*floor-prefix[m]
       if state not in nxt or total<nxt[state]: nxt[state]=total
    if sub==0: break
    sub=(sub-1)&available
  dp=nxt
 raw2=dp[(n,full)]+sum(prices_half)
 return Fraction(raw2,2)
def main():
 gm=load(GROUP,'grp',HASHES['group']); old=load(OLD,'old',HASHES['old']); core=load(CORE,'core',HASHES['core'])
 _search=load(SEARCH,'search',HASHES['search'])
 rng=random.Random(2026100614); rows=[]
 for ci in range(6):
  n=3+ci%5
  times={x:{t for t in range(8) if rng.randrange(3)==0} for x in range(n)}
  ind,groups,meta=gm.tables(times,2); light=meta['rest']; exact=old.exact_oracle(times)
  vector_sets=[[0]*len(light),[1 if i%2==0 else -1 for i in range(len(light))],
               [((i+ci)%3)-1 for i in range(len(light))]]
  case=[]
  for vi,p in enumerate(vector_sets):
   value=dual(groups,n,2,light,p)
   core_bound,core_raw=core.evaluate(times,2,[Fraction(x,2) for x in p],gm,scale=1000000)
   if value>exact or Fraction(core_raw)<value:
    raise AssertionError((ci,vi,str(value),exact,str(core_raw)))
   case.append({'vector':vi,'price_halves':p,'old_floor_dual':str(value),
                'exact_assignment_optimum':exact,'full_core_bound':core_bound,
                'full_core_fixedpoint_value':str(core_raw),'checks':'dual<=exact and full_core>=dual'})
  rows.append({'case':ci,'n':n,'times':{str(x):sorted(v) for x,v in times.items()},
               'exact_optimum':exact,'vectors':case})
 print(json.dumps({'status':'PASS','cases':rows,'vector_checks':18},indent=2))
if __name__=='__main__':main()

