"""Second, independently expressed table and Markdown reconstruction."""
import os
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[v]='1'
from collections import defaultdict
from math import comb
from fractions import Fraction
from scipy.special import betaincinv
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3'); PS=(100,95,90,80,70)
THRESH={p:tuple((p*v+99)//100 for v in (363,111,252)) for p in PS}
def interval(k,n):
 if not n:return None
 return [float(betaincinv(k,n-k+1,.025)) if k else 0.0,float(betaincinv(k+1,n-k,.975)) if k<n else 1.0]
def tables(rows):
 groups=defaultdict(dict)
 for r in rows:
  assert r['id'] not in groups[r['trial']]
  groups[r['trial']][r['id']]=r
 summary={}; paired={}
 for arm in ARMS:
  for scope in ('all','en','fi'):
   picked={i:v[arm] for i,v in groups.items() if arm in v and (scope=='all' or v[arm]['language']==scope)}
   key=arm+'/'+scope; summary[key]={}
   if arm!='K0':
    assert all('K0' in groups[i] and groups[i]['K0']['language']==r['language'] for i,r in picked.items());paired[key]={}
   for z,p in enumerate(PS):
    q=str(p);n=len(picked);C=Q=E=0;fails=defaultdict(int); shell=[];table=[0,0,0,0]
    for trial,r in picked.items():
     C+=r['C'];Q+=r['Q'][q];E+=r['E'][q]
     if r['C']:
      fail=''.join(k for k,t in zip('RJM',THRESH[p]) if r[k]<t) or 'none';fails[fail]+=1
     if r['E'][q] and (z==0 or not r['E'][str(PS[z-1])]):shell.append(trial)
     if arm!='K0':table[2*int(groups[trial]['K0']['E'][q])+int(r['E'][q])]+=1
    summary[key][q]={'n':n,'C':C,'C_CI':interval(C,n),'Q':Q,'Q_CI':interval(Q,n),'E':E,'E_CI':interval(E,n),'E_over_C':E/C if C else None,'E_over_C_CI':interval(E,C),'failures':dict(sorted(fails.items())),'new_E_ids':sorted(shell)}
    if arm!='K0':
     c00,c01,c10,c11=table; discord=c01+c10
     pv=float(min(Fraction(1),Fraction(2*sum(comb(discord,i) for i in range(min(c01,c10)+1)),2**discord))) if discord else 1.0
     paired[key][q]={'n':n,'K0_E':c10+c11,'arm_E':c01+c11,'00':c00,'01':c01,'10':c10,'11':c11,'arm_minus_K0':(c01-c10)/n if n else None,'two_sided_p':pv}
 return {'thresholds':THRESH,'summary':summary,'paired':paired}
def render(obj):
 s='| arm/scope | p | n | C | Q | E | E/C | 95% E interval |\n|---|---:|---:|---:|---:|---:|---:|---|\n'
 for group,rows in obj['summary'].items():
  for p,v in rows.items():
   ratio='undefined' if v['E_over_C'] is None else format(v['E_over_C'],'.8f')
   interval='undefined' if v['E_CI'] is None else '[%.8g, %.8g]'%tuple(v['E_CI'])
   s+='| %s | %s | %d | %d | %d | %d | %s | %s |\n'%(group,p,v['n'],v['C'],v['Q'],v['E'],ratio,interval)
 s+='\n| arm/scope | p | paired n | K0 E | arm E | 00 / 01 / 10 / 11 | difference | exact p |\n|---|---:|---:|---:|---:|---|---:|---:|\n'
 for group,rows in obj['paired'].items():
  for p,v in rows.items():s+='| %s | %s | %d | %d | %d | %d / %d / %d / %d | %.8f | %.8g |\n'%(group,p,v['n'],v['K0_E'],v['arm_E'],v['00'],v['01'],v['10'],v['11'],v['arm_minus_K0'],v['two_sided_p'])
 return s
