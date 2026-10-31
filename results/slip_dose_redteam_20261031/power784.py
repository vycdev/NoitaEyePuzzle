print('784_POWER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from decision784 import *
def boundaries():
    proof=[]
    for alpha in [.01,.002]:
        ds=np.arange(4097);ks=binom.isf(alpha,ds,.5).astype(int)+1;points=[]
        for d,k in zip(ds,ks):
            d=int(d);k=int(k)
            if k<=d:assert tail(k,d-k)<alpha
            if k>0 and k-1<=d:assert tail(k-1,d-k+1)>=alpha
            points.append([d,k if k<=d else None])
        proof.append({'alpha':alpha,'minimum_favourable':next(d for d,k in points if k is not None),'boundaries':points})
    write(G/'POWER_BOUNDARIES.json',proof)
    write(D/'POWER_BOUNDARY_CONTROL.json',{'utc':utc(),'totals_checked':4097,'alphas':[.01,.002],'minimum_favourable':[7,9],'both_sides_each_count':True,'actual_finalizer_rehearsal':'FINALIZER_REHEARSAL.json','bulk_hash':filehash(G/'POWER_BOUNDARIES.json')})
    checkpoint('power_boundaries')
def planning(n=4096,nn=1024,reps=4000):
    rng=np.random.default_rng(784030000);s=dict(controls_done=True,failed_control=False,complete=True,rebuild_fault=False,instrument=True,power_A=True,power_B=True,built={q:True for q in QS},logic_repairs=0,no_value_repairs=0,formatting_repairs=0)
    out={}
    for part,rate in [('A',.045),('A',.009),('B',.009),('B',.03),('B',.045)]:
        labs=Counter()
        for rep in range(reps):
            ac=int(rng.binomial(n,rate));p=[]
            for j,pb in enumerate([.009,.033,.0002]):
                m=nn if j==2 else n;x=int(rng.hypergeometric(ac,n-ac,m)) if j==2 else ac
                both=int(rng.binomial(x,pb));loss=int(rng.binomial(m-x,pb));p.append(tail(x-both,loss))
            d={'K0':p[0],'R63':p[1],'null':p[2],'LATE5_R63':0.,'late_corner_share':.5,'J_inside':True,'M_inside':True,'E8':.227,'Omega_all':1.,'Omega_corners':1.,'corners':ac}
            z={'dials':{q:dict(d) for q in QS}}
            label=decisions(z,s)[part];labs[label]+=1
        success=sum(v for lab,v in labs.items() if (lab in ['Q6_HOLDS','Q6_BEATS'] if part=='A' and rate==.045 else lab=='Q6_FADES' if part=='A' else lab in ['DIAL_KEEPS','DIAL_CANDIDATE']))
        out[f'{part}/{rate}']={'reps':reps,'labels_in_rule_order':{lab:labs[lab] for lab in (ALABELS if part=='A' else BLABELS)},'success':event([True]*success+[False]*(reps-success))}
    pA=out['A/0.045']['success']['rate']>=.8 and out['A/0.009']['success']['rate']>=.8;pB=out['B/0.03']['success']['rate']>=.8
    write(D/'POWER.json',{'utc':utc(),'n':n,'nulln':nn,'planning':out,'conditional_statistical_power_A':pA,'conditional_statistical_power_B':pB,'qualification':'Same Bernoulli cell vector against independent-coupled reference vectors; whole actual first-match finalizer, all non-rate nuisance conditions supplied true. Five dials perfectly coupled, so no independent-menu boost. Actual FAILED_CONTROL preempts all inferential success; its attainable labelled power is zero.','actual_label_power':0})
    st=state();st.update(power_A=pA,power_B=pB);seal(st);checkpoint('planning_power',conditional_A=pA,conditional_B=pB)
if __name__=='__main__':
    if sys.argv[1]=='boundaries':boundaries()
    else:planning()
