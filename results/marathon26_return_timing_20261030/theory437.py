from study437 import *
import random

def exact(k,L=8):
    N=len(k['actions'][0]);read=k['read'];aa=k['actions'];left=tuple(aa[0]);right=tuple(aa[1]);states={(left,right):1};risk=[];hit=[]
    for lag in range(1,L+1):
        risk.append(sum(states.values())*3);h=0;new=collections.defaultdict(int)
        for (x,y),mass in states.items():
            for a in range(3):
                if x[read[a]]==y[read[a]]:h+=mass
                else:new[tuple(x[j] for j in aa[a]),tuple(y[j] for j in aa[a])]+=mass
        hit.append(h);states=new
    # Weighted by3^(8-l) for window hazard comparisons on the full3^8 word space.
    w=[3**(L-l) for l in range(1,L+1)]
    return dict(risk=risk,first_returns=hit,h=[h/r if r else None for h,r in zip(hit,risk)],window_risk=[sum(risk[l]*w[l] for l in range(lo,hi)) for lo,hi in [(0,4),(4,8)]],window_returns=[sum(hit[l]*w[l] for l in range(lo,hi)) for lo,hi in [(0,4),(4,8)]],enumerated_words=3**L)

def stage2():
    start=clock('Stage2 exact stationary counterexample')
    r=random.Random(437020000);out=[]
    for N in [7,8,9]:
        read=[0,2,4]
        for attempt in range(1,2001):
            actions=[]
            for a in range(3):
                while True:
                    u=r.sample(range(N),N)
                    if all(u[b]!=read[a] for b in read):actions.append(u);break
            if actions[0]==actions[1]:continue
            k=dict(read=read,actions=actions);v=exact(k)
            early=v['window_returns'][0]/v['window_risk'][0];late=v['window_returns'][1]/v['window_risk'][1] if v['window_risk'][1] else 0
            if late>early+.02 and any(v['h'][j] is not None and v['h'][j+1] is not None and v['h'][j+1]>v['h'][j]+.05 for j in range(7)):
                # Independent exhaustive word-by-word oracle, including physical fixed-sigma relation.
                rr=[0]*8;hh=[0]*8;covariance=0
                for word in itertools.product(range(3),repeat=8):
                    x=actions[0][:];y=actions[1][:];sigma=[0]*N
                    for p in range(N):sigma[x[p]]=y[p]
                    live=True
                    for ell,a in enumerate(word):
                        assert y==[sigma[z] for z in x] and x!=y
                        assert x[read[a]]!=x[actions[a][read[a]]] # repeated token no double
                        if live:rr[ell]+=1;hh[ell]+=x[read[a]]==y[read[a]]
                        if x[read[a]]==y[read[a]]:live=False
                        x=[x[j] for j in actions[a]];y=[y[j] for j in actions[a]];covariance+=1
                assert all(rr[l]==v['risk'][l]*3**(7-l) and hh[l]==v['first_returns'][l]*3**(7-l) for l in range(8))
                out.append(dict(N=N,A=3,seed=437020000,attempt=attempt,key=k,exact=v,early4=early,late4=late,physical_covariance_ticks=covariance,stationary_iid_tokens=True,merges=0,universal_no_double=True));break
        else:raise AssertionError('no exact counterexample in finite search')
    doc='''# Fixed-action hazard theory, step437

Let D map sites to labels, U_a=S T_a, and r_a be the fixed reader.
An emission is D(r_a), followed by D <- D U_a. On a shared suffix,
E= sigma D implies E U_a= sigma D U_a. Thus sigma=E D^-1 stays fixed,
while P=D^-1 E is updated to U_a^-1 P U_a; its cycle type is fixed.
An equal-token return at a tick occurs exactly when r_a is fixed by P,
equivalently when the emitted label lies in Fix(sigma). Its probability
depends on the distribution of P relative to the read bank and current token,
not merely on the number of fixed points or the conjugacy class.

For a stationary iid letter distribution p(a), let the killed transition
kernel K retain only branches whose current outputs differ. With initial
postfork distribution v and k=1-K1, first-return hazard is
h(l)=v K^(l-1) k / (v K^(l-1)1). The fork-conditioned initial law is generally
not stationary or quasi-stationary. A time-homogeneous killed chain can
have rising, falling or oscillating hazards. The exact finite counterexamples
in THEORY.json refute the proposed non-increasing theorem at N7, N8 and N9,
A3, with stationary iid inputs, legal no-double fixed actions, no merger,
and covariance checked on every branch of all3^8 shared words. Any fixed
action can be written S T_a for an arbitrary fixed S by T_a=S^-1 U_a.
Thus no added queue, clock or nonstationarity is logically necessary.

A precise restricted theorem does hold: if the killed chain starts in a
quasi-stationary law vK=lambda v, then h(l)=1-lambda for every observable l.
Proof: substitute v K^(l-1)=lambda^(l-1)v into the displayed ratio.
Mixtures of geometric survival laws have non-increasing hazards: posterior
weight shifts toward smaller hazards; h(l+1)-h(l)=-Var_l(p)/(1-E_l p).
Neither property follows from stationary letter actions alone.

The smallest useful structural change relative to isotropically averaged
priors is geometric: localize the fixed-point agreement region relative
to a nonuniform read bank, and let the common action transport that region.
Moving the region changes when reader origins enter it while its size fixes
an amplitude parameter. This is an intended timing lever, not a theorem of
independent full-source E8/S2 effects. Fixed right actions preserve the198
label-equivariance criterion exactly and cannot merge unequal decks (271).
Under different future tokens P need not be conjugated by one common U;
source-equality and changing-token effects must be measured separately.
Spatial translation can be a gauge if the read bank is translated too;
our proposed offset translates only action geometry with the reader held fixed.

No positive empirical floor bound follows from covariance. Triangle maps
compose consistently only on the actual shared overlap, and distinct support
may remain inadequate as in380. Main-run floors remain empirical outcomes.
'''
    (OUT/'THEORY.md').write_text(doc)
    save('THEORY.json',dict(claim='REFUTED',counterexamples=out,restricted_theorem='Constant hazard from quasi-stationary initialization; decreasing hazard for fixed geometric mixtures only.',smallest_structure='No new dynamical state required; action/read-bank localization breaks isotropic averaging.',theory_file=pin(OUT/'THEORY.md'),report_scope='See THEORY.md for derivation, proof and limits.'))
    save('VERDICT.json',dict(verdict='STAGE2_COMPLETE',next=NEXT));report();assert clock('Stage2 complete')-start<=1500

if __name__=='__main__':stage2()
