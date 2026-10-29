"""Full-alphabet N83 counterexample, including primitive action mixing."""
from common import *
from fractions import Fraction as F
import numpy as np

def inverse(p):return [p.index(i) for i in range(len(p))]
def compose(a,b):return [a[b[i]] for i in range(len(a))]
def cycle(n,sites):
    p=list(range(n))
    for x,y in zip(sites,sites[1:]+sites[:1]):p[x]=y
    return p

def main():
    clock('Stage1 full-bank mixing counterexample before')
    N=83;A=30
    readers=[0,1]+list(range(4,32))
    outside=[i for i in range(N) if i not in readers]
    U=[cycle(N,[0,1,2]),cycle(N,[1,2])]
    for a,reader in enumerate(readers[2:],start=2):
        U.append(cycle(N,[reader]+outside) if a==2 else cycle(N,[reader,2]))
    assert len(U)==A
    assert all(sorted(u)==list(range(N)) for u in U)
    assert all(U[a][s]!=readers[a] for a in range(A) for s in readers)
    delta=compose(inverse(U[0]),U[1])
    weights=[9971]+[1]*29
    denom=sum(weights)
    h1=F(sum(w for a,w in enumerate(weights) if delta[readers[a]]==readers[a]),denom)
    numerator=0
    for a,wa in enumerate(weights):
        d=compose(inverse(U[a]),compose(delta,U[a]))
        numerator+=wa*sum(wb for b,wb in enumerate(weights) if d[readers[b]]==readers[b])
    h2=F(numerator,denom**2)
    assert h1==F(29,10000) and h2>h1
    # Irreducibility of the positive-probability permutation walk.
    reached={0}
    while True:
        new=reached|{u[i] for u in U for i in reached}
        if new==reached:break
        reached=new
    assert len(reached)==N
    assert U[0][3]==3  # positive self-loop + irreducibility => aperiodic
    M=np.zeros((N,N));w=np.zeros(N)
    for a,weight in enumerate(weights):
        for i in range(N):M[i,U[a][i]]+=weight/denom
        w[readers[a]]+=weight/denom
    v=np.array([int(delta[i]==i) for i in range(N)],dtype=float)
    curve=[]
    for ell in range(1,65):curve.append(float(w@v));v=M@v
    assert abs(curve[0]-float(h1))<1e-14 and abs(curve[1]-float(h2))<1e-14
    dump('FULL_BANK_WITNESS.json',dict(status='PASS',N=N,A=A,read=readers,
        U=U,first_fork=[0,1],delta=delta,shared_iid_weights=weights,weight_denominator=denom,
        h1_fraction=[h1.numerator,h1.denominator],h2_fraction=[h2.numerator,h2.denominator],
        rise_fraction=[(h2-h1).numerator,(h2-h1).denominator],
        full_action_orbit=83,positive_self_loop_site=3,aperiodic=True,
        universal_no_double=True,full_support_shared_source=True,
        agreement_probability_every_tick=1,curve=curve,
        conclusion='Even a primitive/full-orbit shared-iid action walk need not have decreasing occupancy; stationarity and reader independence matter.',
        limitation='counterexample continuation is not S0; does not establish its optimum'))
    clock('Stage1 full-bank mixing counterexample checkpoint PASS')

if __name__=='__main__':main()
