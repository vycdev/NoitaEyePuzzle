print('793_DONOR_ENTRY',flush=True); import faulthandler; faulthandler.enable()
from base793 import *
from observer793 import from_spans,observe
from pilot793 import base,insert

def formula(lengths,starts,s):
 eligible=[i for i,l in enumerate(lengths) if l>=24+s];hist=collections.Counter()
 for u in range(s,max(lengths,default=0)):
  active=[i for i in eligible if lengths[i]>u]
  if len({starts[i] for i in active})>=2:hist[len(active)]+=1
 pairs=sum(starts[i]!=starts[j] and min(lengths[i],lengths[j])>=24+s for i,j in itertools.combinations(range(len(lengths)),2))
 return dict(R=sum(k*n for k,n in hist.items()),J=sum(hist.values()),M=pairs,largest=max(hist,default=1),histogram={str(k):v for k,v in sorted(hist.items())})

def supplied(lengths,starts,s):
 hs=[]
 for i,j in itertools.combinations(range(len(lengths)),2):
  n=min(lengths[i],lengths[j]);d=starts[j]-starts[i]
  if n>=24+s and d:hs.append([i,j,d,starts[i]+s,starts[i]+n])
 return from_spans([starts[i]+lengths[i]+1 for i in range(len(lengths))],hs)

def run():
 clock('stage3_donor_before');assert read(D/'ANCESTRY.json')['status']=='COMPLETE'
 count=0;witnesses=[];literal=0
 for d in range(2,6):
  patterns=[list(range(30,30+4*d,4)),[40]*d,[30+4*(i//2) for i in range(d)]]
  for lengths in itertools.product([23,24,26,27,32],repeat=d):
   for starts in patterns:
    for s in [0,3]:
     a=formula(lengths,starts,s);b=supplied(lengths,starts,s)
     assert all(a[k]==b[k] for k in a),(lengths,starts,s,a,b)
     assert 2*a['J']<=a['R']<=d*a['J'] and a['largest']<=d and a['M']<=math.comb(d,2)
     count+=1
  for n in [23,24,26,27,32]:
   for starts in patterns:
    pt=base();plan=insert(pt,range(d),starts,list(range(500000,500000+n)))
    lengths=[min(n,L[i]-starts[i]) for i in range(d)]
    for s in [0,3]:
     a=formula(lengths,starts,s);b=observe(pt,s);assert all(a[k]==b[k] for k in a)
     literal+=1;witnesses.append(dict(degree=d,lengths=lengths,starts=starts,s=s,**a))
 save('DONOR_BOUNDS.json',dict(status='COMPLETE',scope='Forced copy graph of physically disjoint donor blocks, one occurrence per donor/body, no accidental cross-column or cross-donor literal24 match and mismatch-separated maximal copies. Not a bound on arbitrary literal text.',finite_span_checks=count,full_literal_checks=literal,witnesses=witnesses,unclipped=dict(R='sum d_k*(ell_k-s)',J='sum (ell_k-s)',M='sum binom(d_k,2)',histogram='h[d] = sum_{k:d_k=d}(ell_k-s)',conditions='ell_k>=24+s and all start clocks distinct within donor; otherwise zero or use clipped formula'),clipped=dict(eligible='E={i:ell_i>=24+s}',active='E_u={i in E:ell_i>u}, u>=s',component='One class of size |E_u| iff at least two distinct occurrence starts appear in E_u; otherwise no class.',R='sum_u |E_u|*1(distinct starts>=2)',J='sum_u 1(distinct starts>=2)',M='number of pairs i<j with starts_i!=starts_j and min(ell_i,ell_j)>=24+s'),inequalities=['2J<=R<=5J','largest<=5 on this forced graph','M<=sum binom(d_k,2)'],exceptions=['Overlapping physical donor spans can join donor graphs or overwrite earlier copies.','Different donor IDs can share book coordinates or accidentally equal literal24 strings.','Repeated letters matter when they create a shifted literal24 run; isolated equal letters are not edges.','Periodic donors and transitive cross-offset joins can identify different donor columns, exceeding degree5 and changing J.','Coincident occurrence starts remove that pair from shifted geometry and can independently violate same-clock24 after the fork.','Clipping below24+s removes pair eligibility; s3 requires original27 before discarding3, not a second end trim.','Adjacent donor blocks without a mismatch separator can form a longer maximal run, changing eligibility/M.'],native24='Same-clock no24 is checked separately at s0 after the first fork. A donor repeated at equal clocks for24 characters can be illegal even when it contributes no shifted window.'))
 save('STAGE3_DONOR_CHECKPOINT.json',dict(clock=clock('stage3_donor_after'),finite_span_checks=count,full_literal_checks=literal))
if __name__=='__main__':run()
