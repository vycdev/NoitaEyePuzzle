print('787_POWER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from decision787 import *
def base():return dict(K0_F1L=0.,K0_FSL=0.,I_SB3L=1.,null=0.,late_I=0.,late_arc=0.,late_corner_share=.5,J_inside=True,M_inside=True,corner_E8=.227,Omega_all=1.,Omega_corners=1.,corners=100)
def run(n=4096,nn=1024,reps=4000):
 checkpoint('stage3_power_before');s=state();s.update(complete=True,instrument=True,power_A=True,power_B=True)
 bounds=[]
 for alpha,part in [(.01,'A'),(.002,'B')]:
  points=[]
  for d in range(n+1):
   k=int(binom.isf(alpha,d,.5))+1
   for w in [k-1,k]:
    if 0<=w<=d:
     p=tail(w,d-w);z={'Q4':base(),'I_ARC':base()};z['Q4'if part=='A'else'I_ARC']['K0_F1L']=p;lab=decisions(z,s)[part]
     assert(lab in ['Q4_KEEPS','Q4_CANDIDATE']if part=='A'else lab=='ARC_JOINS')==(p<alpha)
   points.append([d,k if k<=d else None])
  bounds.append(dict(alpha=alpha,minimum_favourable=next(d for d,k in points if k is not None),points=points))
 write(G/'power/count_boundaries.json',bounds);write(D/'POWER_BOUNDARIES.json',dict(totals=n+1,alpha=[.01,.002],minimum_favourable=[7,9],actual_decisions_called=True,sha256=filehash(G/'power/count_boundaries.json')))
 rng=np.random.default_rng(787040000);out={}
 def comparison(ac,rate,m=n):
  x=int(rng.hypergeometric(ac,n-ac,m))if m!=n else ac;both=int(rng.binomial(x,rate));loss=int(rng.binomial(m-x,rate));return tail(x-both,loss)
 scenarios=[('A_keep',.03,.10),('A_fade',.009,.10),('A_plan',.042,.10),('B_join',.025,.10),('B_lowcorner',.005,.10),('B_lowlate',.025,.01),('B_bothlow',.005,.01)]
 for name,rate,late in scenarios:
  labs=Counter();part=name[0]
  for rep in range(reps):
   ac=int(rng.binomial(n,rate));z={'Q4':base(),'I_ARC':base()};v=z['Q4'if part=='A'else'I_ARC'];v.update(K0_F1L=comparison(ac,.01),K0_FSL=comparison(ac,.013),I_SB3L=comparison(ac,.025),null=comparison(ac,.0002,nn),corners=ac)
   lc=int(rng.binomial(n,.28 if part=='A'else late));v['late_I']=comparison(lc,.006)
   labs[decisions(z,s)[part]]+=1
  good=sum(v for k,v in labs.items()if k in ['Q4_KEEPS','Q4_CANDIDATE'])if name in ['A_keep','A_plan']else labs['Q4_FADES']if name=='A_fade'else labs['ARC_JOINS']
  out[name]=dict(CMm5=rate,LATE5=.28 if part=='A'else late,reps=reps,labels_in_rule_order={k:dict(k=labs[k],share=labs[k]/reps)for k in(ALABELS if part=='A'else BLABELS)},success=event([1]*good+[0]*(reps-good)))
 pA=out['A_keep']['success']['rate']>=.8 and out['A_fade']['success']['rate']>=.8;pB=out['B_join']['success']['rate']>=.8
 write(D/'POWER.json',dict(n=n,nulln=nn,planning=out,power_A=pA,power_B=pB,qualification='Whole first-match decision function. Independent Bernoulli endpoint vectors conditional on each primary count; parent null uses a hypergeometric common-trial subset. Omega and candidate non-rate nuisance conditions are supplied true. These conditional planning powers do not measure unknown nuisance probabilities.'))
 s=state();s.update(power_A=pA,power_B=pB);seal(s);checkpoint('stage3_power_complete',power_A=pA,power_B=pB)
if __name__=='__main__':run(*map(int,sys.argv[1:]))
