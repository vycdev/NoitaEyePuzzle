"""Second exact scorer: explicit BE recipes and backward base elimination.

Written separately from Ideal; no call to its emission, geometry, window,
transition or key-weight code. Shares only the pinned parameter/model inputs.
"""
from fractions import Fraction as R
from itertools import product,permutations
from math import ceil,lcm,factorial,comb,perm
import numpy as np
D=2**53
NAMES=list(permutations(range(3)))
class Independent:
    def __init__(self,model):
        self.t=[]
        for logs in model['log2_tables']:
            rows=[]
            for a,b,c in np.exp2(np.array(logs)).reshape(-1,3):
                x=ceil(float(a)*D);y=ceil(float(a+b)*D);rows.append([x,y-x,D-y])
            self.t.append(rows)
        ep=ceil(.12*D);self.noise=[R(D-ep,D),R(ep,2*D)];self.u=[R(x,D) for x in self.t[0][0]]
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

def key_mass(p,row):
    n=p['n'];g=n-3;c=R(ceil(float(p['c'])*D),D);total=R(0)
    for code,count in row['coefficients'].items():
        code=int(code);k=code//100;nf=(code//10)%10;ng=code%10
        shuffle=R(factorial(k),factorial(3)*factorial(g)*perm(max(3,g),k))*c**k*(1-c)**(3-k)
        crossing=c*R(g+3,3*g*n);normal=1-3*crossing
        action=R(1,g)**(3-k)*((1-c)*R(1,n)/normal)**nf*((1-c)*R(2,n*(g-1))/normal)**ng*(crossing/normal)**(k-nf-ng)
        total+=int(count)*shuffle*action/comb(n,3)
    return total
