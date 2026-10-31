print('776_REDUCER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from native776 import *
from scipy.stats import beta
from decision776 import finalizer

def cp(k,n):return [float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.]
def selected(counts,menus,draws,metadata,seed):
 # The two halves contain disjoint whole keys. No winner is selected from test rows.
 assert counts.shape[0]==len(metadata)and len(metadata)%4==0
 train=np.arange(0,len(metadata),2);test=np.arange(1,len(metadata),2);tot=counts[train,:,-1].sum(axis=0);best=min(range(len(menus)),key=lambda j:(-int(tot[j]),tuple(menus[j])));x=counts[test,best,-1].astype(np.float64);h=int(x.sum());n=len(x)*draws;r=h/n
 rng=np.random.default_rng(seed);bs=[]
 for at in range(0,2000,50):bs.extend((x[rng.integers(0,len(x),(min(50,2000-at),len(x)))].sum(axis=1)/n).tolist())
 lo,hi=np.quantile(bs,[.025,.975]).tolist()if h else cp(0,n)
 idx=np.argsort(x)[::-1][:max(1,math.ceil(.01*len(x)))];languages={}
 for lang in ['en','fi']:
  ii=[j for j,ki in enumerate(test)if metadata[ki]['language']==lang];hk=int(x[ii].sum());nn=len(ii)*draws;languages[lang]=dict(hits=hk,trials=nn,keys=len(ii),rate=hk/nn,exact95=cp(hk,nn))
 return dict(best_index=best,S=menus[best],training_hits=int(tot[best]),training_trials=len(train)*draws,training_keys=len(train),hits=h,trials=n,keys=len(test),all_keys=len(metadata),draws_per_key=draws,rate=r,cluster95=[lo,hi],zero_count_exact95=cp(h,n)if h==0 else None,top_one_percent_key_hit_share=float(x[idx].sum()/h)if h else None,languages=languages,prefix_hits=counts[test,best].sum(axis=0).astype(int).tolist(),bootstrap=bs,key_hits=x.astype(int).tolist(),heldout_indices=test.tolist())
def safe_ratio(a,b):return None if b==0 else a/b

def likelihood(summary):
 out={};rng=np.random.default_rng(776090000)
 for mask in ['MASK1','MASK2']:
  r=summary['R_6_3'][mask];k=summary['K0'][mask];l=summary['K0_LOW'][mask];den=max(k['rate'],l['rate']);est=safe_ratio(r['rate'],den)
  a=np.array(r['bootstrap']);b=np.maximum(k['bootstrap'],l['bootstrap']);lo=r['cluster95'][0]/max(k['cluster95'][1],l['cluster95'][1])if max(k['cluster95'][1],l['cluster95'][1])else 0.;hi=safe_ratio(r['cluster95'][1],max(k['cluster95'][0],l['cluster95'][0]))
  # Bootstrap the ratio itself when neither denominator arm has a zero aggregate count.
  if k['hits']>0 and l['hits']>0:
   z=np.divide(a,b,out=np.full_like(a,np.inf),where=b>0);lo=float(np.quantile(z,.025));hu=float(np.quantile(z,.975));hi=hu if math.isfinite(hu)else None
  out[mask]=dict(estimate=est,bounds=[lo,hi],denominator='K0'if k['rate']>=l['rate']else'K0_LOW',bound_not_point_when_zero=est is None,method='whole-key bootstrap2000; CP substitutes bounds for zero counts')
 a,b=out['MASK1'],out['MASK2'];out['joint']=dict(estimate=a['estimate']*b['estimate']if a['estimate']is not None and b['estimate']is not None else None,bounds=[a['bounds'][0]*b['bounds'][0],a['bounds'][1]*b['bounds'][1]if a['bounds'][1]is not None and b['bounds'][1]is not None else None],caveat='Requested conservative product bounds; pair multiplication assumes no key dependence. These are products of marginal95 intervals, not a separately proved joint95 interval; same-key direct estimate is reported separately.')
 return out

def clean_summary(summary):
 return {m:{i:{k:v for k,v in q.items()if k not in ['bootstrap','key_hits','heldout_indices']}for i,q in v.items()}if m!='LR'else v for m,v in summary.items()}
