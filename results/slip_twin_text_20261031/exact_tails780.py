print('780_EXACT_TAILS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,decimal
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
from functools import lru_cache
@lru_cache(None)
def exact_tail(w,l):
 n=w+l;den=1<<n
 if w==0:num=den
 elif w<=n//2:
  term=1;low=1
  for k in range(w-1):term=term*(n-k)//(k+1);low+=term
  num=den-low
 else:
  term=math.comb(n,w);num=term
  for k in range(w,n):term=term*(n-k)//(k+1);num+=term
 with decimal.localcontext()as ctx:
  ctx.prec=50;p=decimal.Decimal(num)/decimal.Decimal(den);scientific=f'{p:.12E}'
 return dict(n10=w,n01=l,exact_numerator=str(num),denominator_power2=n,decimal50=str(p),scientific=scientific,log10=float(p.log10())if num else None)
def main():
 clock('exact_tail_presentation_before');sources={'main':read(D/'MAIN_TABLES.json')['comparisons'],'report':read(D/'REPORT_TABLES.json')['comparisons'],'report_effects':read(D/'REPORT_EFFECTS.json')['comparisons']};out={};underflow=[]
 for name,comp in sources.items():
  out[name]={}
  for key,eps in comp.items():
   out[name][key]={}
   for ep,x in eps.items():
    z=exact_tail(x['n10'],x['n01']);p=float(decimal.Decimal(z['decimal50']));assert(int(z['exact_numerator'])*100<(1<<z['denominator_power2']))==(x['p_R']<.01)
    if 1e-15<=p<=1-1e-15:assert abs(p-x['p_R'])<1e-12,(name,key,ep,p,x['p_R'])
    out[name][key][ep]=z
    if x['p_R']==0:underflow.append(dict(group=name,comparison=key,endpoint=ep,scientific=z['scientific'],log10=z['log10']))
 save('EXACT_PAIRED_TAILS.json',dict(passed=True,definition='sum_{k=n10}^{n10+n01} binomial(n10+n01,k) / 2^(n10+n01), evaluated with exact Python integers;50-digit Decimal rendering',groups=out,float_underflows=underflow,all_threshold_predicates_identical=True,scientific_measurements_changed=0))
 r=read(D/'REPAIRS.json');assert r['formatting_repairs']==0 and r['no_value_repairs']==1;r['formatting_repairs']=1;r['no_value_repairs']=2;r['events'].append(dict(kind='postcohort_no_value',number=2,description='Auxiliary exact-tail presentation helper used inappropriate numerical equality assertions against floating underflow. Diagnostic attempts exposed exact3.573856773824e-316 and8.240412585495e-281 tails whose SciPy representation is zero. One fix validates every p<.01 predicate with exact integer arithmetic and ordinary non-extreme float tails to1e-12, while rendering all tails from their exact ratios. No cohort row, count, stored float, primitive, label or rule changes.',proof='EXACT_PAIRED_TAILS.json'));r['events'].append(dict(kind='formatting_only',number=1,description='Render very small paired tails with exact integer numerators/powers-of-two and50-digit decimal notation instead of displaying SciPy float underflow as zero. All frozen contingency counts, float fields, p<.01 predicates, labels and scientific measurements are identical.',proof='EXACT_PAIRED_TAILS.json'));save('REPAIRS.json',r);st=state();st['formatting_repairs']=1;st['no_value_repairs']=2;seal(st);save('PAIRED_TAIL_RENDERING.json',dict(passed=True,underflow_count=len(underflow),all_frozen_values_unchanged=True));print('EXACT_PAIRED_TAILS_PASS',len(underflow),flush=True);checkpoint('exact_tail_presentation',passed=True)
if __name__=='__main__':main()
