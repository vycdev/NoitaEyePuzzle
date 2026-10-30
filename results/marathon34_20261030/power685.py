from analysis685 import *
def power(n=4096,null_n=1024):
    import numpy as np
    clock('power_before');rng=np.random.default_rng(685090000+n+null_n);mcs=100000
    # Four mutually exclusive per-machine states: notjoint, joint/no corner,
    # corner/noE, E. Independent whole-machine states give joint=.5 in both,
    # the exact requested marginal rates, nested E/corner/joints, and preserve
    # every conjunction. On E put all three coordinates at T+1, otherwise
    # within corners put all at T-1: band contains T iff >=2.5% E in corners.
    pa=np.array([.5,.36,.133,.007]);pk=np.array([.5,.47,.0287,.0013]);pn=np.array([.97,.03])
    cats=np.array(list(itertools.product(range(4),range(4),range(2))));prob=np.array([pa[a]*pk[k]*pn[z] for a,k,z in cats]);outside=np.array(list(itertools.product(range(4),range(4))));op=np.array([pa[a]*pk[k] for a,k in outside]);success=0;totals=collections.Counter();chunks=1000
    for start in range(0,mcs,chunks):
        m=min(chunks,mcs-start);sub=rng.multinomial(null_n,prob,size=m);rest=rng.multinomial(n-null_n,op,size=m)
        calc=lambda f,g:sub[:,[f(*x) for x in cats]].sum(axis=1)+rest[:,[g(*x) for x in outside]].sum(axis=1)
        ac=calc(lambda a,k,z:a>=2,lambda a,k:a>=2);kc=calc(lambda a,k,z:k>=2,lambda a,k:k>=2);ae=calc(lambda a,k,z:a==3,lambda a,k:a==3);ke=calc(lambda a,k,z:k==3,lambda a,k:k==3)
        aj=calc(lambda a,k,z:a>=1,lambda a,k:a>=1);kj=calc(lambda a,k,z:k>=1,lambda a,k:k>=1)
        w=calc(lambda a,k,z:a>=2 and k<2,lambda a,k:a>=2 and k<2);l=calc(lambda a,k,z:a<2 and k>=2,lambda a,k:a<2 and k>=2)
        nw=sub[:,[(a>=2 and z==0) for a,k,z in cats]].sum(axis=1);nl=sub[:,[(a<2 and z==1) for a,k,z in cats]].sum(axis=1)
        p=binom.sf(w-1,w+l,.5);npv=binom.sf(nw-1,nw+nl,.5)
        corner=(ac>=7*n/64)&(ac>kc)&(p<=.025)&(npv<=.025)
        joints=aj>=kj-.05*n;events=(ae>=4)&(ae>=ke);bands=(ae>=np.ceil(.025*ac))&(ae<=np.floor(.975*ac))
        good=corner&joints&events&bands;success+=int(good.sum())
        for name,v in [('corner_and_tests',corner),('joint_gate',joints),('E_gate',events),('band_gate',bands)]:totals[name]+=int(v.sum())
    z=dict(status='PASS' if cp(success,mcs)[0]>=.8 else 'DESCRIPTIVE_ONLY',n=n,null_n=null_n,simulations=mcs,successes=success,power=success/mcs,Monte_Carlo_exact95=cp(success,mcs),component_passes=dict(totals),planning=dict(arm_corner=.14,K0_corner=.03,arm_E=.007,K0_E=.0013,null_corner=.03,arm_joint=.5,K0_joint=.5),whole_rule='Count threshold, exact paired p<=.025 againstK0 and ownnull subset, joint-.05, E>=4/rate, central95 three coordinate bands all included. Null veto implied absent by paired superiority. No marginal-test proxy.',coordinate_model='Perfectly correlated R/J/M=T+1 for E and T-1 for nonE corners; band inclusion is counted, not assumed.',dependence='Independent arm/K0 categories with exact nested corner/E/joints; shared arm across both paired tests. Whole groups independent. Conditional planning power, not universal worst-case dependence power.',weights='No theorem or power weight')
    save('POWER.json',z);clock('power_checkpoint');return z
if __name__=='__main__':power()
