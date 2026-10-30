"""Independent exact mixed-K controls and serialized counter edge cases."""
from common490 import *
import itertools
from fractions import Fraction as F
import numpy as np
import model490 as M
def general_controls():
    results=[]
    for n in (7,8,9):
        T=np.tile(np.arange(n),(2,1));T[1,[2,4]]=T[1,[4,2]];T[1,[3,5]]=T[1,[5,3]];U=(T+1)%n;inv=np.argsort(U,axis=1);read=np.array([0,2]);mat=np.zeros((n,n))
        for u in U:mat[np.arange(n),u]+=.5
        def step(H,diff):
            same=(H[np.ix_(U[0],U[0])]+H[np.ix_(U[1],U[1])])/2
            return 2*mat@H@mat.T-same if diff else same
        def reward(H,diff):
            return (H[0,2]+H[2,0])/2 if diff else (H[0,0]+H[2,2])/2
        # First fork is averaged uniformly over its two orientations, as in B(I).
        weighted_o=np.zeros(8);weighted_r=np.zeros(8);weighted_f=np.zeros(8)
        for k in range(1,10):
            count=np.zeros(8,int);risk=np.zeros(8,int);first=np.zeros(8,int)
            for initial in (0,1):
                for word in itertools.product((0,1),repeat=8):
                    D=U[initial].copy();E=U[1-initial].copy();alive=True
                    for ell,a in enumerate(word,1):
                        b=1-a if ell<k else a;hit=D[read[a]]==E[read[b]]
                        count[ell-1]+=hit;risk[ell-1]+=alive;first[ell-1]+=alive and hit;alive=alive and not hit
                        D=D[U[a]];E=E[U[b]]
            H=step(np.eye(n),True);pred=[]
            for ell in range(1,9):pred.append(reward(H,ell<k));H=step(H,ell<k)
            np.testing.assert_allclose(count/512,pred,rtol=0,atol=0)
            w=2**(-k) if k<9 else 2**(-8)  # K>=9 is the horizon-censored tail.
            weighted_o+=w*count/512;weighted_r+=w*risk/512;weighted_f+=w*first/512
        # Independent full-relative-state killed DP, with phase survival q=1/2.
        live={};uncond={}
        for a in (0,1):
            delta=tuple(inv[a,U[1-a]])
            for divergent in (False,True):
                live[(delta,divergent)]=live.get((delta,divergent),F(0))+F(1,4)
        uncond=live.copy();rr=[];ff=[];oo=[]
        def advance(states,killed=False):
            nxt={};hitmass=F(0)
            for (d,div),mass in states.items():
                delta=np.array(d)
                for a in (0,1):
                    b=1-a if div else a;w=mass/2;hit=delta[read[b]]==read[a]
                    if hit:hitmass+=w
                    if killed and hit:continue
                    dn=tuple(inv[a,delta[U[b]]])
                    for phase,weight in ((False,F(1,2)),(True,F(1,2))) if div else ((False,F(1)),):
                        key=(dn,phase);nxt[key]=nxt.get(key,F(0))+w*weight
            return nxt,hitmass
        for ell in range(8):
            rr.append(sum(live.values()));live,f=advance(live,True);ff.append(f)
            uncond,o=advance(uncond);oo.append(o)
        np.testing.assert_allclose([float(x) for x in rr],weighted_r,rtol=0,atol=0)
        np.testing.assert_allclose([float(x) for x in ff],weighted_f,rtol=0,atol=0)
        np.testing.assert_allclose([float(x) for x in oo],weighted_o,rtol=0,atol=0)
        # Separate 2N^2 geometric occupancy recursion.
        Hd=step(np.eye(n),True)/2;Hs=Hd.copy();geometric=[]
        for ell in range(8):
            geometric.append(reward(Hd,True)+reward(Hs,False));bb=step(Hd,True);Hs=step(Hs,False)+bb/2;Hd=bb/2
        np.testing.assert_allclose(geometric,weighted_o,rtol=0,atol=0)
        results.append(dict(N=n,K_laws=list(range(1,10)),physical_paths=9*512,geometric_q='1/2',occupancy=[str(x) for x in oo],risk=[str(x) for x in rr],first=[str(x) for x in ff],all_exact=True))
    ps=[F(1,4),F(3,4)];w=[F(1,2),F(1,2)];haz=[]
    for _ in range(8):
        h=sum(a*b for a,b in zip(w,ps));var=sum(a*(b-h)**2 for a,b in zip(w,ps));z=1-h
        wn=[a*(1-b)/z for a,b in zip(w,ps)];hn=sum(a*b for a,b in zip(wn,ps));assert hn-h==-var/z
        haz.append(str(h));w=wn
    return dict(mixed_K=results,geometric_mixture_hazards=haz)
def counter_controls():
    original=M.PAIRS;M.PAIRS=[(0,1,2)];out=[]
    try:
        for hits,end in (([1,4,5,8,9,32,64],67),([5,8],20),([],67),([4,5],8),([64],67)):
            a=list(range(end));b=[x+1000 for x in a];b[:2]=a[:2]
            for ell in hits:
                if 2+ell<end:b[2+ell]=a[2+ell]
            z=M.measure([a,b]);obs=[ell for ell in hits if 2+ell<end and ell<=64]
            assert sum(z['occ'])==len(obs)
            assert sum(z['first'])==bool(obs)
            if obs:assert z['first'][min(obs)-1]==1
            assert sum(z['risk'])==(min(obs) if obs else min(64,end-3))
            assert sum(z['opportunities'])==min(64,end-3)
            out.append(dict(hits=hits,length=end,counts=z))
    finally:M.PAIRS=original
    return out
def main():
    clock('stage2_supplement_and_preflight_start')
    save('CONTROLS.json',dict(status='PASS',general=general_controls(),censoring=counter_controls(),shared_recurrence='independent physical full-K enumeration, full-relative killed DP, N^2 moments, and2N^2 geometric moments agree exactly'))
    clock('stage2_supplement_checkpoint_PASS')
if __name__=='__main__':main()
