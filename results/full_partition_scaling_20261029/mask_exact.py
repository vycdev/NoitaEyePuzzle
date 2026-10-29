"""Exact TC prefix3 return-mask channel without enumerating complete keys.

At clock2, equality cancels the common first action, then the common shuffle:
U_a0 U_b(r_d)=U_a0 U_c(r_e) iff T_b(r_d)=T_c(r_e).
Given q_b=S^-1(r_b),q_c=S^-1(r_c), T_b/T_c are independent priors conditioned
on q not in T(R). Only one-point T marginals are needed. The pair-preimage law
is exactly determined by K~Binomial(min(f,g),C), the number of crossing pairs.
"""
import collections
import itertools
import json
import math
from fractions import Fraction as F
from common import ROOT,canon,clock,save
from source_bounds import parameters
from regression import metrics
C=F(7836693,500000000)

def transposition_prior(n,f,m):
    g=n-f;factors=[]
    for x,y in itertools.combinations(range(n),2):
        weight=(F(2,n*(f-1))*(1-C) if y<f else
                F(2,n*(g-1))*(1-C) if x>=f else C*F(1,n)*(F(1,f)+F(1,g)))
        factors.append((x,y,weight))
    assert sum(w for x,y,w in factors)==1
    current={tuple(range(n)):F(1)}
    for _ in range(m):
        following=collections.defaultdict(F)
        for t,p in current.items():
            for x,y,w in factors:
                v=list(t);v[x],v[y]=v[y],v[x];following[tuple(v)]+=p*w
        current=following
    assert sum(current.values())==1
    return current

def channel(n):
    p=parameters(n,1);a=p['a'];f=p['f'];g=n-f;m=p['m'];r=set(range(a))
    prior=transposition_prior(n,f,m)
    marg=[];normalizers=[]
    for q in range(n):
        row=[[F(0) for v in range(n)] for d in range(a)];z=F(0)
        for t,w in prior.items():
            if q in {t[x] for x in r}:continue
            z+=w
            for d in range(a):row[d][t[d]]+=w
        assert z>0;row=[[v/z for v in rr] for rr in row]
        assert all(sum(rr)==1 for rr in row)
        marg.append(row);normalizers.append(z)
    pairclass=[F(0)]*3
    for k in range(min(f,g)+1):
        pk=math.comb(min(f,g),k)*C**k*(1-C)**(min(f,g)-k)
        pairclass[0]+=pk*F((f-k)*(f-k-1),f*(f-1))
        pairclass[1]+=pk*F((f-k)*k,f*(f-1))
        pairclass[2]+=pk*F(k*(k-1),f*(f-1))
    def pairweight(q1,q2):
        if q1<f and q2<f:return pairclass[0]/math.perm(f,2)
        if q1>=f and q2>=f:return pairclass[2]/math.perm(g,2)
        return pairclass[1]/(f*g)
    assert sum(pairweight(x,y) for x in range(n) for y in range(n) if x!=y)==1
    def overlap(d,e):
        return sum(pairweight(x,y)*sum(marg[x][d][v]*marg[y][e][v] for v in range(n))
                   for x in range(n) for y in range(n) if x!=y)
    diagonal=overlap(0,0);off=overlap(0,1)
    # Reader-position exchangeability is also checked explicitly, not assumed
    # merely from names in the derivation.
    assert overlap(a-1,a-1)==diagonal and overlap(a-1,0)==off
    # Uniform anonymous prefix classes; J=0 means left token absent from the
    # three right tokens, possible only atA4. Every supported text uses>=A-1.
    words=sorted({canon((a0,b,c,d,*efg))
         for a0,b,c,d in itertools.product(range(a),repeat=4) if b!=c
         for efg in itertools.permutations(range(a),3)})
    joint={};rows={}
    for pid,w in enumerate(words):
        j=next((i-3 for i in range(4,7) if w[3]==w[i]),0)
        probs=[F(0)]*4
        for observed in (1,2,3):probs[observed]=diagonal if observed==j else off
        probs[0]=1-sum(probs)
        assert all(v>=0 for v in probs)
        for observed,v in enumerate(probs):joint[pid,(observed,)]=v/len(words)
        rows[j]=list(map(str,probs))
    assert sum(joint.values())==1
    if n in (5,7):
        old=json.loads((ROOT/f'generated/TC_N{n}_prefix3_M.json').read_text())
        expected={(p,tuple(o)):F(v) for p,o,v in old}
        assert joint==expected,'Exact channel fails the historical coefficient census'
    return dict(N=n,A=a,f=f,m=m,action_domain=len(prior),source_classes=len(words),
        G_same=str(diagonal),G_different=str(off),preimage_pair_class_weights=list(map(str,pairclass)),
        no_double_normalizers=list(map(str,normalizers)),channel_by_J=rows,
        metrics=metrics(joint),exact_primary_coefficient_match=n in (5,7))

def main():
    clock('exact_mask_marginal_before');cells={n:channel(n) for n in (5,7,9,11)}
    save('MASK_PREFIX_EXACT.json',dict(status='PASS:exact Fraction channel; N5/N7 all216 cells match primary census',
        cells=cells,proof='Common U_a0 and S cancel in the return equality. Conditional T one-point marginals and exact paired preimages integrate the entire TC prior; global reader symmetry leaves only same/different token overlap.',
        checkpoint=clock('exact_mask_marginal_checkpoint')))
    print({n:(v['metrics']['I'],v['metrics']['Bayes'],v['metrics']['max_posterior']) for n,v in cells.items()})

if __name__=='__main__':main()
