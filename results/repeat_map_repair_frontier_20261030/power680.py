from study680 import *
from final680 import qualifies
import numpy as np
from scipy.stats import binom

def coupling(a,b,mode):
 if mode=='independent':return np.outer(a,b)
 aa=np.cumsum([0,*a]);bb=np.cumsum([0,*b]);z=np.zeros((3,3))
 for i in range(3):
  for j in range(3):
   lo,hi=(bb[j],bb[j+1]) if mode=='positive' else (1-bb[j+1],1-bb[j]);z[i,j]=max(0,min(aa[i+1],hi)-max(aa[i],lo))
 assert np.allclose(z.sum(1),a) and np.allclose(z.sum(0),b)
 return z

def tail(w,l):
 m=w+l;return np.where(m==0,1,binom.sf(w-1,m,.5))

def draw_a(rng,n,size,mode,confirmation=False):
 # Rows: candidate E, corner-only, outside. Columns: K0 same categories.
 probs=coupling([.0025,.0975,.9],[.0013,.0287,.97],mode).ravel()
 z=rng.multinomial(n,probs,size=size).reshape(size,3,3);e=z[:,0,:].sum(1);ke=z[:,:,0].sum(1);c=z[:,:2,:].sum((1,2));kc=z[:,:,:2].sum((1,2))
 cw=z[:,:2,2].sum(1);cl=z[:,2,:2].sum(1);ew=z[:,0,1:].sum(1);el=z[:,1:,0].sum(1)
 pcorner=tail(cw,cl);pbelow=tail(el,ew)
 # Fully specified legal R/J/M planning distribution within corners:
 # E=(363,111,252); non-E equally one of (360,110,250),
 # (368,121,247), (368,106,262), all obey M=R-J.
 no=c-e;types=np.empty((size,3),dtype=np.int64)
 types[:,0]=rng.binomial(no,1/3);types[:,1]=rng.binomial(no-types[:,0],.5);types[:,2]=no-types[:,:2].sum(1)
 low=np.stack([types[:,0],types[:,0]+types[:,2],types[:,0]+types[:,1]],1);high=no[:,None]-low
 bands=((low<np.ceil(.975*c)[:,None])&(high<=(c-np.ceil(.025*c))[:,None])).all(1)&(c>0)
 good=(e>=4)&(pbelow>=.01)&(pcorner<.01) if confirmation else qualifies(e,n,ke,n,pcorner,bands)
 return good,dict(E_zero_discordance=int(((ew+el)==0).sum()),corner_zero_discordance=int(((cw+cl)==0).sum()),band_failures=int((~bands).sum()))

def power(counts=None,destination='POWER.json'):
 clock('stage3_power_before');counts=counts or {'S0_R_8_1':16384,'S0_R_6_1':16384,'S3_R_6_3':16384};rng=np.random.default_rng(680030000);size=200000;a=[];b=[]
 for arm,n in counts.items():
  for mode in ('independent','positive','negative'):
   main,ties=draw_a(rng,n,size,mode);confirm,cties=draw_a(rng,16384,size,mode,True);ok=main&confirm;k=int(ok.sum());a.append(dict(arm=arm,n=n,coupling=mode,whole_qualify_and_confirm_power=k/size,Monte_Carlo_exact95=cp(k,size),qualifying_power=float(main.mean()),confirmation_power=float(confirm.mean()),ties=ties,confirmation_ties=cties))
 for overlap in (0,.00005,.0001):
  for source_dependence in ('shared_baseline','independent_source_baseline'):
   # E=.0001 candidate, E=.001 K0. Two S0 candidates share their actual baseline.
   # Conditional independent candidate draws given each baseline; tested overlap
   # covers Frechet lower endpoint, midpoint and upper endpoint.
   success=np.ones(size,dtype=bool);ties={};cache={}
   for arm,n in counts.items():
    source=arm.split('_',1)[0] if source_dependence=='independent_source_baseline' else 'shared'
    key=(source,n)
    if key not in cache:cache[key]=rng.binomial(n,.001,size)
    ke=cache[key];both=rng.binomial(ke,overlap/.001);only=rng.binomial(n-ke,(.0001-overlap)/.999);w=ke-both;l=only;success &= tail(w,l)<.01;ties[arm]=int(((w+l)==0).sum())
   k=int(success.sum());b.append(dict(overlap_E=overlap,source_dependence=source_dependence,whole_NOT_REPAIRED_power=k/size,Monte_Carlo_exact95=cp(k,size),zero_discordance=ties))
 minimum=min([v['Monte_Carlo_exact95'][0] for v in a]+[v['Monte_Carlo_exact95'][0] for v in b]);out=dict(status='PASS' if minimum>=.8 else 'UNPOWERED',seed=680030000,simulations_per_scenario=size,counts=counts,planning_a=dict(candidate_E=.0025,candidate_corners=.10,K0_E=.0013,K0_corners=.03),planning_b=dict(candidate_E=.0001,K0_E=.001),qualification_and_confirmation=a,whole_below_branch=b,minimum_tested_lower95=minimum,method='Simulation of exact discrete paired tests and the complete count/rate/corner/band predicates, plus independent fresh confirmation. No asymptotic p-values. Monte Carlo precision intervals are exact binomial intervals, not an exact analytic power claim.',planning_assumptions='Marginal rates do not specify a unique whole-rule power: paired dependence and within-corner R/J/M are unspecified. We explicitly complete these using three 3x3 coupling laws and the legal coordinate distribution in draw_a. The below branch requires every available candidate, with shared same-source K0 and tested cross-source dependence. These are conditional planning powers, not distribution-free guarantees.',language='Pooled power binds; separate language verdicts receive no additional80% power claim.')
 save(destination,out);clock('stage3_power_checkpoint');return out
if __name__=='__main__':power()
