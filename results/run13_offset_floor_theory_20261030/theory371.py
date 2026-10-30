"""Exact lifted relative process, rational N83 reference, saved-path audit."""
import json,math,sys,statistics
from fractions import Fraction
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
from anatomy371 import P,INPUTS,clock
def predictions(k,p,q,keep=False):
 n=len(k['deck']);A=len(k['read']);read=k['read'];e=next(i for i in range(n) if i not in read);U=k['actions'];IU=[]
 for u in U:
  inv=[0]*n
  for i,v in enumerate(u):inv[v]=i
  IU.append(inv)
 d=list(range(n));vl=vr=-1;hl=hr=[0,0,0];out=[];states=[]
 for a,b in zip(p,q):
  ql=read[(sum(hl)-a)%A if k['id']=='LF4' else a];qr=read[(sum(hr)-b)%A if k['id']=='LF4' else b]
  l=e if ql==vl else ql;j=d[e] if d[qr]==vr else d[qr]
  out.append(l==j)
  if keep:states.append({'fixed':sum(i==v for i,v in enumerate(d)),'histories_equal':hl==hr,'compatible_last':(vl<0 and vr<0) or (vl>=0 and vr>=0 and d[vl]==vr),'l':l,'j':j})
  d=[IU[a][d[s]] for s in U[b]];vl=IU[a][l];vr=IU[a][j];hl=hl[1:]+[a];hr=hr[1:]+[b]
 return out,states
def falling_ref(f,m,n=83):
 return Fraction(math.comb(f,m),math.comb(n,m)) if f>=m else Fraction(0)
def runmask(x):
 c=0;best=0;div=next((i for i,v in enumerate(x) if not v),len(x))
 for v in x[div+1:]:
  c=c+1 if v else 0;best=max(best,c)
 return best
def main():
 clock('before_stage2_saved_N83_evaluation');stats=defaultdict(Counter);rows=[];ticks=0;pairchecks=0
 for step,path,pin in INPUTS:
  for line in open(path):
   q=json.loads(line)
   if q.get('control'):continue
   for i,j in combinations(range(9),2):
    eq,states=predictions(q['key'],q['pt'][i],q['pt'][j],True);assert eq==[a==b for a,b in zip(q['S'][i],q['S'][j])];ticks+=len(eq);pairchecks+=1
    # Maximal source stretches, conditioned to lie after actual first output fork.
    d=next((t for t,v in enumerate(eq) if not v),len(eq));pt=[a==b for a,b in zip(q['pt'][i],q['pt'][j])];s=None
    for t in range(d+1,len(pt)+1):
     v=t<len(pt) and pt[t]
     if v and s is None:s=t
     if not v and s is not None:
      if t-s>=13:
       f=states[s]['fixed'];m=len(set(q['S'][i][s:s+13]));ref=falling_ref(f,m);r={'step':step,'arm':q['id'],'trial':q['trial'],'i':i,'j':j,'start':s,'length':t-s,'fixed':f,'distinct_first13':m,'compatible_state':states[s]['histories_equal'] and states[s]['compatible_last'],'run13_on_shared_stretch':runmask([False]+eq[s:t])>=13,'uniform_class_first13_reference':float(ref)};rows.append(r);key=(step,q['id']);stats[key]['stretches']+=1;stats[key]['compatible']+=r['compatible_state'];stats[key]['survivors']+=r['run13_on_shared_stretch']
       for w in range(s,t-12):
        stats[key]['source_13_windows']+=1;co=states[w]['histories_equal'] and states[w]['compatible_last'];ff=states[w]['fixed'];mm=len(set(q['S'][i][w:w+13]));ok=all(eq[w:w+13]);stats[key]['exact_success_windows']+=ok
        if co:
         stats[key]['covariant_windows']+=1
         if mm>ff:stats[key]['certified_insufficient_fixed_faces']+=1;assert not ok
         elif not ok:stats[key]['orientation_killed_windows']+=1
        else:stats[key]['boundary_windows_requiring_full_transfer']+=1
      s=None
 refs=[]
 for support in [0,2,16,24,32,40,48,64,80,83]:
  f=83-support
  for m in [2,4,8,13]:
   q=falling_ref(f,m);refs.append({'support':support,'fixed':f,'distinct_reads':m,'q_exact':str(q),'q':float(q),'necessary_rho_36_one_window':float(Fraction(1,10)/(36*q)) if q else None,'independent_opportunity_rho_36':(1-.9**(1/36))/float(q) if q else None,'necessary_expected_supplied_opportunities':.1/float(q) if q else None})
 summary=[]
 for key,c in sorted(stats.items()):
  rr=[r for r in rows if (r['step'],r['arm'])==key];summary.append({'step':key[0],'arm':key[1],**dict(c),'fixed_range':[min(r['fixed'] for r in rr),max(r['fixed'] for r in rr)],'median_fixed':statistics.median(r['fixed'] for r in rr),'median_uniform_class_first13_reference':statistics.median(r['uniform_class_first13_reference'] for r in rr)})
 (P/'generated/N83_SAVED_WINDOWS.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
 out={'formula':'THEORY.md; exact lifted relative state, no orientation-independence assumption','toy':{k:v for k,v in json.load(open(P/'TOYS.json')).items() if k!='cases'},'N83_pair_checks':pairchecks,'N83_equality_predicate_ticks':ticks,'N83_mismatches':0,'saved_summaries':summary,'uniform_class_reference_only':refs,'cycle_type_insufficiency_witness':{'N':83,'read':[0,1],'spare':2,'actions':'identity for both letters','left_state':'identity deck, history zeros, absent last','common_word':[0]*13,'sigma_good_swap':[3,4],'sigma_bad_swap':[0,3],'covariant_last':'absent on both','q_good':1,'q_bad':0,'same_cycle_type':'2,1^81'},'checkpoint':clock('stage2_complete')}
 (P/'STAGE2.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['saved_summaries','uniform_class_reference_only']},indent=2))
if __name__=='__main__':main()
