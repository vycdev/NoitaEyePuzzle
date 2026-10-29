"""Certified sharp bound for a collision relaxation, NOT the deck family.

The relaxation admits arbitrary deterministic output words obeying framing,
83 labels, zero doubles, and the requested concentration/return floors. It
retains transitivity/PSD of all collision indicators because the witness is
an actual set of words. It drops only realization by one letter-action key.
"""
from common import *
from validate import recount
from fractions import Fraction as F
from itertools import combinations
import math

PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)

def slope(bins):
    xs=(2.5,6.5,12.5,24.5)
    weights=(144,144,288,576)
    ys=[math.log((c+.5)/w) for c,w in zip(bins,weights)]
    mean=sum(x*w for x,w in zip(xs,weights))/sum(weights)
    return sum(w*(x-mean)*y for x,y,w in zip(xs,ys,weights))/sum(w*(x-mean)**2 for x,w in zip(xs,weights))

def witness():
    d=[[0]*9 for _ in range(9)]
    for (i,j),v in zip(combinations(range(9),2),PREFIX):d[i][j]=d[j][i]=v
    S=[]
    for i,L in enumerate(LENGTHS):
        word=[]
        for t in range(L):
            # Equal through the declared prefix; split permanently afterwards.
            phase=min(j for j in range(9) if j==i or t<d[i][j])
            # Only the two d24/d20 triples receive late return windows.
            if i in (0,1,2) and 41<=t<=56:phase=0
            if i in (6,7,8) and 37<=t<=52:phase=6
            # Disjoint parity palettes guarantee zero doubles, including
            # every phase change at a fork/window boundary.
            word.append(2*((t+phase)%11)+(t%2))
        S.append(word)
    tree=[]
    for i,j in combinations(range(9),2):
        tree.append(next((t for t,(x,y) in enumerate(zip(S[i],S[j])) if x!=y),min(len(S[i]),len(S[j]))))
    assert tuple(tree)==PREFIX
    return S

def main():
    clock('Stage2 before certified collision relaxation')
    assert json.loads((OUT/'VALIDATION.json').read_text())['status']=='PASS'
    S=witness();v=recount(S)
    assert not v['doubles']
    assert F(*v['b_fraction'])>=F('110.904')
    assert F(*v['C6_fraction'])>=F('32.509')
    assert v['S2']>=40
    assert v['bins'][:3]==[0,0,0]
    assert v['bins'][3]==v['S2']
    dump('RELAXATION.json',dict(status='CERTIFIED_RELAXATION_ONLY',
        deck_realization_certified=False,source_law_replaced=False,
        objective='ratio of expected counts',upper_bound_fraction=[1,1],
        lower_bound_for_relaxation_fraction=[1,1],
        universal_dual_certificate='S2-L = count(lags1..16) >= 0; hence L/S2 <= 1 for S2>=40',
        primal_certificate='deterministic word witness, exact prefix tree, zero doubles, all scalar floors; all collision matrices are genuine equivalence relations',
        witness_scalars=v,witness_b=float(F(*v['b_fraction'])),
        witness_C6=float(F(*v['C6_fraction'])),witness_slope=slope(v['bins'][:4]),
        Eye_F_late_fraction=[17,33],upper_minus_Eye_fraction=[16,33],
        inference='The relaxation cannot prove OBSTRUCTION; 1 is not certified attainable by a fixed action law at S0.',
        output_labels=len(set(x for s in S for x in s))))
    dump('generated/relaxation_words.json',S)
    clock('Stage2 collision relaxation checkpoint exact maximum 1')

if __name__=='__main__':main()
