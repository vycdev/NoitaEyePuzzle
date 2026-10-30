"""Independent directed generator-path prior and finite source latent checks."""
import itertools as it,math
from collections import defaultdict
from fractions import Fraction as Q
from functools import lru_cache
C=Q(7836693,500000000)

class NamedPrior:
    def __init__(self,p,named=True):
        assert named;self.n,self.a,self.f,self.m=(p[k] for k in ('n','a','f','m'));self.regions={};self.norms={}
    def region(self,F):
        if F in self.regions:return self.regions[F]
        n=self.n;G=tuple(x for x in range(n) if x not in F);f=len(F);g=len(G)
        shuffles=defaultdict(Q)
        # Enumerate the factory's shuffle, matching-order and Bernoulli coins.
        for sf,sg,xf,xg in it.product(it.permutations(F),it.permutations(G),it.permutations(F),it.permutations(G)):
            base=list(range(n))
            for x,y in zip(F,sf):base[x]=y
            for x,y in zip(G,sg):base[x]=y
            for coins in it.product((False,True),repeat=min(f,g)):
                s=base[:];w=Q(1,math.factorial(f)**2*math.factorial(g)**2)
                for x,y,cross in zip(xf,xg,coins):
                    w*=C if cross else 1-C
                    if cross:s[x],s[y]=s[y],s[x]
                shuffles[tuple(s)]+=w
        assert sum(shuffles.values())==1
        # Enumerate every directed endpoint recipe rather than use the pair formula.
        steps=[]
        for x in range(n):
            same=F if x in F else G;other=G if x in F else F
            for cross in [False,True]:
                ys=other if cross else tuple(y for y in same if y!=x)
                for y in ys:steps.append((x,y,(C if cross else 1-C)/n/len(ys)))
        assert sum(w for _,_,w in steps)==1
        effects=defaultdict(Q)
        for recipe in it.product(steps,repeat=self.m):
            t=list(range(n));w=Q(1)
            for x,y,v in recipe:t[x],t[y]=t[y],t[x];w*=v
            effects[tuple(t)]+=w
        assert sum(effects.values())==1;self.regions[F]=(shuffles,effects);return shuffles,effects
    def mass(self,R,S,T):
        n=self.n;pairs=list(it.combinations(range(n),2));out=Q();terms=[]
        for extra in it.combinations([x for x in range(n) if x not in R],self.f-self.a):
            F=tuple(sorted((*R,*extra)));shuffles,effects=self.region(F)
            base=shuffles[S]/math.perm(n,self.a)/math.comb(n-self.a,self.f-self.a);w=base
            for r,k in zip(R,T):
                pair=pairs[k];tr=list(range(n));tr[pair[0]],tr[pair[1]]=tr[pair[1]],tr[pair[0]]
                nk=(F,S,tuple(sorted(R)),r)
                if nk not in self.norms:
                    self.norms[nk]=sum((v for t,v in effects.items() if all(S[t[rb]]!=r for rb in R)),Q())
                normal=self.norms[nk];assert normal>0
                w*=effects[tuple(tr)]/normal
            out+=w;terms.append((F,w))
        return out,terms

def literal_source_probability(p,text):
    """Finite latent sum: enumerate motif tokens, child choices, per-column
    base/fork injections, and overwritten block tokens. No shared scorer call.
    Independent coin variables for noisy cells are integrated as rational factors.
    """
    a=p['a'];lens=p['lengths'];pref=[]
    for i in range(9):
        for j in range(i+1,9):pref.append(next((t for t in range(min(lens[i],lens[j])) if text[i][t]!=text[j][t]),min(lens[i],lens[j])))
    if pref!=p['prefix']:return Q()
    opens=[max(pref[sum(8-k for k in range(min(i,j)))+abs(j-i)-1] for j in range(9) if i!=j) for i in range(9)]
    assert p['block_length']==1 and [f[0] for f in p['forks']]==[1,2,3,4,5]
    # The conditional surviving children follow by requiring the literal tree.
    survivor_children=[(0,),(0,2),(0,),(0,1,2),(0,1,2)]
    forks={t:(group,ch) for t,group,ch in p['forks']}
    @lru_cache(None)
    def column(t,overwrites):
        over=dict(overwrites);be_cells=tuple(over.get('be',())) if False else ()
        # Overwrites is (body, expected token) for motif and block cells.
        for body,token in overwrites:
            if text[body][t]!=token:return Q()
        active=[i for i in range(9) if t<lens[i] and i not in over]
        fork=forks.get(t);assignments=list(it.permutations(range(a),len(fork[1]))) if fork else [()]
        subtotal=Q()
        for base,vals in it.product(range(a),assignments):
            latent=[base]*9
            if fork:
                for child,letter in zip(fork[1],vals):
                    for i in child:latent[i]=letter
            prob=Q(1,a*len(assignments))
            for i in active:
                if t<=opens[i]:prob*=int(text[i][t]==latent[i])
                else:prob*=Q(22,25) if text[i][t]==latent[i] else Q(3,25*(a-1))
            subtotal+=prob
        return subtotal
    total=Q()
    for m in range(p['motif_min'],p['motif_max']+1):
        starts=[list(range(opens[i]+1,lens[i]-m-off+1)) for i,off in zip((1,2),p['motif_offsets'])]
        for s1,s2 in it.product(*starts):
            for tokens in it.product(range(a),repeat=m):
                motif={}
                for body,start,off in zip((1,2),(s1,s2),p['motif_offsets']):
                    assert off>=m
                    for shift in (0,off):
                        for k in range(m):motif[body,start+shift+k]=tokens[k]
                for children in it.product(*survivor_children):
                    # Sum the visible block token independently per block column.
                    baseweight=Q(1,(p['motif_max']-p['motif_min']+1)*len(starts[0])*len(starts[1])*a**m*math.prod(map(len,survivor_children)))
                    v=baseweight
                    blocks={t+1:p['forks'][k][2][child] for k,(t,child) in enumerate(zip([1,2,3,4,5],children))}
                    for t in range(max(lens)):
                        cells={i:tok for (i,k),tok in motif.items() if k==t}
                        if t in blocks:
                            z=Q()
                            for token in range(a):
                                overwritten={**cells,**{i:token for i in blocks[t]}}
                                z+=column(t,tuple(sorted(overwritten.items())))/a
                            v*=z
                        else:v*=column(t,tuple(sorted(cells.items())))
                        if not v:break
                    total+=v
    return total
