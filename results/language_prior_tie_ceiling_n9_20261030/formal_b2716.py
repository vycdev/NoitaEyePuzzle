"""Exact nominal B2 polynomial; copied backward engine, not a new prior.

This distinguishes model equality from binary table and evaluation rounding.
"""
from fractions import Fraction as R
from itertools import product,permutations
from math import ceil,lcm,factorial,comb,perm
import numpy as np
D=2**80
NAMES=list(permutations(range(3)))
class FormalB2:
    def __init__(self,model):
        # Exact polynomial using the frozen exp2 table entries as binary
        # rationals and the intended22/25,3/50 noise channel. No rounding in
        # sums/products. Tables need not have exactly unit row sums.
        self.t=[]
        for logs in model['log2_tables']:
            rows=[]
            for row in np.exp2(np.asarray(logs)).reshape(-1,3):
                exact=[R.from_float(float(v))*D for v in row]
                assert all(q.denominator==1 for q in exact)
                rows.append([int(q) for q in exact])
            self.t.append(rows)
        self.noise=[R(22,25),R(3,50)]
        self.u=[R(x,D) for x in self.t[0][0]]
    def word(self,word):
        value=R(1);prefix=[]
        for x in word:
            ctx=0
            for z in prefix[-4:]:ctx=ctx*3+z
            value*=R(self.t[min(len(prefix),4)][ctx][x],D);prefix.append(x)
        return value
    def reverse(self,ev):
        next_values=[1]*(3**min(len(ev),4));den=1
        for t in reversed(range(len(ev))):
            ed=lcm(*(x.denominator for x in ev[t]));nums=[x.numerator*(ed//x.denominator) for x in ev[t]]
            current=[];size=len(next_values)
            for ctx in range(3**min(t,4)):
                current.append(sum(self.t[min(t,4)][ctx][x]*nums[x]*next_values[(ctx*3+x)%size] for x in range(3)))
            next_values=current;den*=ed*D
        return R(next_values[0],den)
    def likelihood(self,p,text):
        opens=[0]*9;idx=0
        for i in range(9):
            for j in range(i+1,9):
                opens[i]=max(opens[i],p['prefix'][idx]);opens[j]=max(opens[j],p['prefix'][idx]);idx+=1
        forks={t:ch for t,g,ch in p['forks']};cache={}
        def col(t,observed,name):
            key=(t,tuple(observed),name)
            if key in cache:return cache[key]
            ch=forks.get(t,[]);assign=list(permutations(range(3),len(ch)));v=[]
            for hidden in range(3):
                value=R(0)
                for labels in assign:
                    origins={body:labels[j] for j,bodies in enumerate(ch) for body in bodies}
                    z=R(1)
                    for b in observed:
                        start=origins.get(b,hidden);end=name[text[b][t]]
                        if t<=opens[b]:z*=int(start==end)
                        else:z*=self.noise[start!=end]
                    value+=z
                v.append(value/len(assign))
            cache[key]=v;return v
        total=R(0)
        early_options=[[(0,1,2)],[(3,),(5,)],[(4,)],[(6,),(7,),(8,)]]
        for m in range(p['motif_min'],p['motif_max']+1):
            starts0=list(range(opens[1]+1,p['lengths'][1]-m-p['motif_offsets'][0]+1))
            starts1=list(range(opens[2]+1,p['lengths'][2]-m-p['motif_offsets'][1]+1))
            geometry_den=len(starts0)*len(starts1)*(p['motif_max']-p['motif_min']+1)
            for s0,s1,last in product(starts0,starts1,range(3)):
                overwritten={};groups=[[] for j in range(m)]
                for b,s,off in [(1,s0,p['motif_offsets'][0]),(2,s1,p['motif_offsets'][1])]:
                    for at in [s,s+off]:
                        for j in range(m):overwritten[b,at+j]=j;groups[j].append((b,at+j))
                observed_groups=[[text[b][t] for b,t in g if (b,t)!=(last,6)] for g in groups]
                if any(len(set(g))!=1 for g in observed_groups):continue
                rawmotif=[g[0] for g in observed_groups]
                for name in NAMES:
                    motif=[name[x] for x in rawmotif]
                    for chosen in product(*early_options):
                        overrides={t:ch for t,ch in zip(range(2,6),chosen)};overrides[6]=(last,)
                        if any(len({text[b][t] for b in ch})!=1 for t,ch in overrides.items()):continue
                        weight=self.word(motif)/geometry_den/R(6*18)
                        for t,ch in overrides.items():weight*=self.u[name[text[ch[0]][t]]]
                        ev=[]
                        for t in range(max(p['lengths'])):
                            obs=[b for b in range(9) if t<p['lengths'][b] and (b,t) not in overwritten and b not in overrides.get(t,())]
                            ev.append(col(t,obs,name))
                        total+=weight*self.reverse(ev)
        return total
