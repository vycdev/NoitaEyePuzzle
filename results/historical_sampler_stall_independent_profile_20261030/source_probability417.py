"""Exact rational likelihood of a complete N5/N7 source text.

Integrate motif geometry and the surviving BE choices. Each motif token is
observed in at least three copies, so token summation reduces to equality
checks rather than A**M enumeration. Independent from157's vector scorer.
"""
import functools
import itertools
import math
from fractions import Fraction as F
from source_helpers417 import openings,old

def probability(p,text):
    a=p['a'];lens=p['lengths'];opens=openings(p)
    if old.tree(text)!=p['prefix']:return F(0)
    forks={t:(g,ch) for t,g,ch in p['forks']}
    @functools.lru_cache(None)
    def background(t,observed):
        if not observed:return F(1)
        if t not in forks:
            total=F(0)
            for base in range(a):
                prob=F(1)
                for i in observed:
                    if t<=opens[i]:
                        if text[i][t]!=base:prob=F(0);break
                    else:prob*=F(22,25) if text[i][t]==base else F(3,25*(a-1))
                total+=prob
            return total/a
        group,children=forks[t];parent={i:k for k,ch in enumerate(children) for i in ch}
        total=F(0)
        for base in range(a):
            for vals in itertools.permutations(range(a),len(children)):
                prob=F(1)
                for i in observed:
                    before=vals[parent[i]] if i in parent else base
                    if t<=opens[i]:
                        if text[i][t]!=before:prob=F(0);break
                    else:prob*=F(22,25) if text[i][t]==before else F(3,25*(a-1))
                total+=prob
        return total/(a*math.perm(a,len(children)))
    before=F(1)
    choices={2:[[0,1,2]],3:[[3],[5]],4:[[4]],5:[[6],[7],[8]]}
    for t in range(6):
        if t not in choices:
            before*=background(t,tuple(range(9)));continue
        terms=F(0)
        for child in choices[t]:
            if len({text[i][t] for i in child})!=1:continue
            terms+=background(t,tuple(i for i in range(9) if i not in child))/a
        before*=terms/len(choices[t])
    if not before:return F(0)
    result=F(0)
    for m in range(p['motif_min'],p['motif_max']+1):
        starts=[range(6,lens[i]-m-off+1) for i,off in zip((1,2),p['motif_offsets'])]
        mixture=F(0)
        for s1,s2 in itertools.product(*starts):
            mapping={}
            tokens=[[] for _ in range(m)]
            for body,start,off in zip((1,2),(s1,s2),p['motif_offsets']):
                for shift in (0,off):
                    for k in range(m):
                        mapping[body,start+shift+k]=k
                        tokens[k].append((body,start+shift+k))
            for child in (0,1,2):
                if any(len({text[i][t] for i,t in cells if (i,t)!=(child,6)})!=1 for cells in tokens):
                    continue
                prob=F(1,3*a**(m+1)) # last BE child/token and all motif tokens
                for t in range(6,max(lens)):
                    observed=tuple(i for i in range(9) if t<lens[i]
                        and (i,t) not in mapping and (i,t)!=(child,6))
                    prob*=background(t,observed)
                mixture+=prob
        result+=mixture/(len(starts[0])*len(starts[1]))
    return before*result/(p['motif_max']-p['motif_min']+1)
