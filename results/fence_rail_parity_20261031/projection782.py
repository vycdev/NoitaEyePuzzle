print('782_PROJECTION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from base782 import *
def bucket(d):return str(d)if d<=8 else'9-12'if d<=12 else'13-16'if d<=16 else'17-24'if d<=24 else'25+'
def pb(ps,lo,hi):
 v=np.array([1.])
 for p in ps:v=np.convolve(v,[1-p,p])
 return float(v[max(0,lo):min(len(v),hi+1)].sum())
def freeze(arith):
 from scipy.stats import binom
 kernel=read(ROOT/'results/tie_kernel_source_20261031/KERNEL_TABLES.json')['groups']['763/K0/ALL']['pooled'];cells={}
 for arm in DIALS:
  ids=plan782(arm)['ids'];langs={}
  for lang in ['en','fi']:
   books=[b for b in S.books()if b['language']==lang];pis=[S.model(b)['freq']for b in books];chance=float(np.mean([sum(pi*pi)for pi in pis]));probs=[[]for _ in range(5)]
   # Expected kernel rate integrating accidental class-label equality under an iid unigram approximation.
   for i,j,f in S.TREE:
    differing=0
    for t in range(f,min(L[i],L[j])):
     d=t-f
     if 1<=d<=64:
      bb=0 if d<=4 else 1 if d<=8 else 2 if d<=16 else 3 if d<=32 else 4;same=ids[OFF[i]+t]==ids[OFF[j]+t];pd=binom.pmf(np.arange(differing+1),differing,1-chance);total=0.
      for past,weight in enumerate(pd):
       rt=kernel['tied'].get(bucket(past),{}).get('rate');ru=kernel['unequal'].get(bucket(past),{}).get('rate');rt=rt if rt is not None else 1/83;ru=ru if ru is not None else 1/83;total+=float(weight)*(rt if same else chance*rt+(1-chance)*ru)
      probs[bb].append(total)
     differing+=ids[OFF[i]+t]!=ids[OFF[j]+t]
   bins=[sum(p)for p in probs];langs[lang]=dict(chance=chance,bins=bins,S2=sum(bins[:4]),S2_band_share=pb(sum(probs[:4],[]),45,95),bin1_share=pb(probs[0],0,6))
  cells[arm]=dict(ties_settle0=arith[arm]['0']['tie_bins'],languages=langs,pooled={f:sum(x[f]for x in langs.values())/2 for f in ['S2','S2_band_share','bin1_share']},pooled_bins=[sum(x['bins'][i]for x in langs.values())/2 for i in range(5)])
 old=read(ROOT/'results/map_corner_confirm_20261031/MAIN_TABLES.json')['groups'];irr=old['IRREG_R6_3/all'];rail=old['R_6_3/all'];ref=read(P779/'MAIN_TABLES.json')['groups']['R63_SB3L/all'];ratio=[irr['bins'][i]['median']/rail['bins'][i]['median']for i in range(5)];predbins=[ratio[i]*ref['raw_bins'][i]['median']for i in range(5)]
 cells['IRREG_SB3L']=dict(method='752 IRREG/R63 per-bin median ratio times779 R63_SB3L median; S2 ratio separately',ratios=ratio,bins=predbins,S2=irr['S2']['median']/rail['S2']['median']*ref['scalar']['S2']['median'])
 save('PROJECTIONS_PRE_DRAW.json',dict(frozen_before_first_fresh_source_draw=True,kernel_pin=sha(ROOT/'results/tie_kernel_source_20261031/KERNEL_TABLES.json'),method='771 tied/unequal kernel integrated over iid-unigram chance labels for forced source classes. Expected rates summed; independent Bernoulli Poisson-binomial S2/bin1 shares. No fitted covariance or guarantee, no selector.',cells=cells));return cells
