"""Deterministic source entropy sandwich for the unchanged small-N tree.

Conditional on motif geometry and surviving BE child choices T, source text
is a product of untouched background columns, the visible shared motif, and
five independent visible BE tokens. Thus H(P|T) is computable exactly up to
logarithms of rational masses, and H(P|T)<=H(P)<=H(P|T)+H(T).
Global anonymous relabelling subtracts log2(A!) because every supported text
uses at least A-1 letters. This is a source entropy result, not MI by itself.
"""
import itertools
import math
from fractions import Fraction as F
from common import load
old=load('results/differential_crib_solver_20261029/model.py','step142_source')
EPS=F(3,25)

def compositions(n,a):
    if a==1:yield (n,);return
    for k in range(n+1):
        for rest in compositions(n-k,a-1):yield (k,)+rest

def noisy_column(a,k):
    if k==0:return 0.
    entropy=0.;mass=F(0)
    for counts in compositions(k,a):
        probability=sum((1-EPS)**v*(EPS/(a-1))**(k-v) for v in counts)/a
        mult=math.factorial(k)//math.prod(math.factorial(v) for v in counts)
        mass+=mult*probability
        entropy-=float(mult*probability)*math.log2(float(probability))
    assert mass==1
    return entropy

def parameters(n,scale):
    p=old.params(n)
    p['f']=max(p['a'],p['f']) # explicit N5 extension, unchanged at all other Ns
    p['lengths']=[x*scale for x in p['lengths']]
    assert p['block_length']==1 and [x[0] for x in p['forks']]==[1,2,3,4,5]
    return p

def openings(p):
    mat=[[0]*9 for _ in range(9)];z=0
    for i in range(9):
        for j in range(i+1,9):mat[i][j]=mat[j][i]=p['prefix'][z];z+=1
    return list(map(max,mat))

def source_entropy(p):
    a=p['a'];lens=p['lengths'];opens=openings(p)
    hk=[noisy_column(a,k) for k in range(10)]
    hnoise=-(1-float(EPS))*math.log2(1-float(EPS))-float(EPS)*math.log2(float(EPS)/(a-1))
    forks={t:(g,ch) for t,g,ch in p['forks']}
    def background(t,remaining):
        if not remaining:return 0.
        fork=forks.get(t)
        if fork:
            group,ch=fork
            # Called only where all children remain observed.
            assert all(any(i in remaining for i in child) for child in ch)
            outside=[i for i in remaining if i not in group]
            return math.log2(math.perm(a,len(ch)))+base_entropy(t,outside)
        return base_entropy(t,remaining)
    def base_entropy(t,remaining):
        deterministic=sum(t<=opens[i] for i in remaining)
        noisy=len(remaining)-deterministic
        return math.log2(a)+noisy*hnoise if deterministic else hk[noisy]
    hb=math.fsum(background(t,[i for i in range(9) if t<lens[i]]) for t in range(max(lens)))
    # Source rejection is exactly the following geometry condition, probability1/6:
    # BE after fork1 must select the left triple; after fork2 either singleton;
    # after fork3 the singleton. The other two BE choices remain uniform3-way.
    removed={2:{0,1,2},3:{3},4:{4},5:{6}}
    pre=math.fsum(background(t,[i for i in range(9) if i not in removed.get(t,set())]) for t in range(6))
    conditional=[];geometry=[]
    for m in range(p['motif_min'],p['motif_max']+1):
        coverage=[];start_counts=[]
        for body,off in zip((1,2),p['motif_offsets']):
            starts=list(range(opens[body]+1,lens[body]-m-off+1))
            assert starts and off>=m
            start_counts.append(len(starts))
            coverage.append([F(sum(s<=t<s+m or s+off<=t<s+off+m for s in starts),len(starts))
                             for t in range(max(lens))])
        tail=0.
        for t in range(6,max(lens)):
            active={i for i in range(9) if t<lens[i]};k=len(active)
            probs=coverage[0][t],coverage[1][t]
            expected=0.
            for x,y in itertools.product((0,1),repeat=2):
                weight=(probs[0] if x else 1-probs[0])*(probs[1] if y else 1-probs[1])
                over=({1} if x else set())|({2} if y else set())
                if t==6:
                    val=sum(hk[k-len(over|{child})] for child in (0,1,2))/3
                else:val=hk[k-len(over)]
                expected+=float(weight)*val
            tail+=expected
        conditional.append(pre+tail+(m+5)*math.log2(a))
        geometry.append(sum(math.log2(z) for z in start_counts))
    ht=math.log2(len(conditional))+sum(geometry)/len(geometry)+math.log2(18)
    hcond=sum(conditional)/len(conditional)-math.log2(math.factorial(a))
    cap=sum(lens)*math.log2(a)-math.log2(math.factorial(a))
    return dict(H_P_lower=hcond,H_P_upper=min(cap,hcond+ht),
        H_geometry=ht,H_background=hb,H_conditional_text=sum(conditional)/len(conditional),
        log2_global_orbit=math.log2(math.factorial(a)),H_noisy_columns=hk,
        per_cell_noise_entropy=hnoise,tree_acceptance='1/6',opens=opens,
        positive_source_support_lower_log2=max(0,sum(lens[i]-opens[i]-1 for i in range(9))
           -4*p['motif_max']-7)*math.log2(a))

def key_capacity(p):
    n,a,m=p['n'],p['a'],p['m']
    domain=old.transposition_domain(n,m)
    support=math.comb(n,a)*math.factorial(n)*domain**a
    return dict(support=support,bits=math.log2(support),action_domain=domain,
        proof='Canonicalize ordered readers by global letter permutation. Absorb any reset-label bijection into legal conjugate S/read/actions. For a fixed canonical named ciphertext each such key decodes at most one class. Count allS and exact-m effective factor products, ignoring no-double restrictions and factor collisions.')

def bell_restricted(length,n):
    row=[1]+[0]*n
    for _ in range(length):row=[0]+[row[r-1]+r*row[r] for r in range(1,n+1)]
    return sum(row)

def support_caps(p):
    length=sum(p['lengths']);a=p['a'];n=p['n']
    logp=length*math.log2(a)-math.log2(math.factorial(a))
    logq=math.log2(bell_restricted(length,n))
    sameclock=sum(math.log2(bell_restricted(sum(t<x for x in p['lengths']),n))
                  for t in range(max(p['lengths'])))
    z=0;bits=0
    for i in range(9):
        for j in range(i+1,9):
            bits+=max(0,min(p['lengths'][i],p['lengths'][j])-p['prefix'][z]-1);z+=1
    return dict(P={'log2':logp},Q={'log2':logq},M={'log2':min(bits,sameclock)},
                return_binary_slots=bits)
