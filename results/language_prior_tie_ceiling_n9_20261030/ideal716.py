"""Exact finite POS likelihood under independent uniform random draws.

No saved source origins, truth, or scores enter this module. Integer forward
elimination carries a common rational denominator at every clock. Threshold
probabilities implement random.random's 53-bit grid; choice/sample are uniform.
"""
import itertools,math,functools
from fractions import Fraction as F
import numpy as np
PERMS=tuple(itertools.permutations(range(3)))
Q=1<<53

def threshold(x):
    q=F.from_float(float(x))*Q
    return -(-q.numerator//q.denominator)

def machine_tables(model):
    tables=[]
    for logs in model['log2_tables']:
        v=np.exp2(np.asarray(logs)).reshape(-1,3);rows=[]
        for x,y,z in v:
            u=threshold(x);w=threshold(float(x+y));rows.append((u,w-u,Q-w))
        assert all(sum(r)==Q and min(r)>0 for r in rows)
        tables.append(rows)
    return tables

def openings(p):
    out=[0]*9;k=0
    for i in range(9):
        for j in range(i+1,9):out[i]=max(out[i],p['prefix'][k]);out[j]=max(out[j],p['prefix'][k]);k+=1
    return out

def integer_vector(values):
    d=math.lcm(*(v.denominator for v in values));return [v.numerator*(d//v.denominator) for v in values],d

def forward_integer(tables,emissions):
    """Independent from448: integer state vector and deferred denominators."""
    alpha=[1];den=1;order=len(tables)
    for t,values in enumerate(emissions):
        ev,ed=integer_vector(values);tab=tables[min(t,order-1)]
        size=3**min(t+1,order-1);nxt=[0]*size
        for ctx,weight in enumerate(alpha):
            if not weight:continue
            for x in range(3):
                if ev[x]:nxt[(3*ctx+x)%size]+=weight*tab[ctx][x]*ev[x]
        alpha=nxt;den*=Q*ed
    return F(sum(alpha),den)

class Ideal:
    def __init__(self,model):
        self.tables=machine_tables(model);self.uni=[F(v,Q) for v in self.tables[0][0]]
        self.edit=F(threshold(.12),Q);self.same=1-self.edit;self.other=self.edit/2
    def window(self,xs):
        ctx=0;num=1
        for t,x in enumerate(xs):
            num*=self.tables[min(t,len(self.tables)-1)][ctx][x]
            ctx=(3*ctx+x)%3**min(t+1,len(self.tables)-1)
        return F(num,Q**len(xs))
    def likelihood(self,p,text):
        lens=p['lengths'];op=openings(p);length=max(lens)
        forks={t:children for t,_,children in p['forks']}
        @functools.lru_cache(None)
        def bg(t,obs):
            children=forks.get(t,[]);parent={b:j for j,ch in enumerate(children) for b in ch}
            assignments=list(itertools.permutations(range(3),len(children)))
            vals=[]
            for base in range(3):
                total=F(0)
                for a in assignments:
                    v=F(1)
                    for b in obs:
                        x=a[parent[b]] if b in parent else base;y=text[b][t]
                        if t<=op[b]:
                            if x!=y:v=F(0);break
                        else:v*=self.same if x==y else self.other
                    total+=v
                vals.append(total/len(assignments))
            return vals
        choices={2:((0,1,2),),3:((3,),(5,)),4:((4,),),5:((6,),(7,),(8,))}
        early=[]
        for perm in PERMS:
            inv=[perm.index(x) for x in range(3)];em=[]
            for t in range(6):
                if t not in choices:
                    v=bg(t,tuple(range(9)));em.append([v[x] for x in inv]);continue
                vals=[F(0)]*3
                for child in choices[t]:
                    if len({text[b][t] for b in child})!=1:continue
                    v=bg(t,tuple(b for b in range(9) if b not in child));be=self.uni[perm[text[child[0]][t]]]/len(choices[t])
                    for z,x in enumerate(inv):vals[z]+=v[x]*be
                em.append(vals)
            early.append(em)
        total=F(0);geometries=0
        for m in range(p['motif_min'],p['motif_max']+1):
            starts=[range(op[b]+1,lens[b]-m-off+1) for b,off in zip((1,2),p['motif_offsets'])]
            denom=6*3*(p['motif_max']-p['motif_min']+1)*len(starts[0])*len(starts[1])
            for ss in itertools.product(*starts):
                mapping={};cells=[[] for _ in range(m)]
                for b,s,off in zip((1,2),ss,p['motif_offsets']):
                    for shift in (0,off):
                        for j in range(m):mapping[b,s+shift+j]=j;cells[j].append((b,s+shift+j))
                for child in range(3):
                    sets=[{text[b][t] for b,t in group if (b,t)!=(child,6)} for group in cells]
                    if any(len(s)!=1 for s in sets):continue
                    motif=[next(iter(s)) for s in sets];geometries+=1
                    for k,perm in enumerate(PERMS):
                        em=list(early[k]);inv=[perm.index(x) for x in range(3)]
                        for t in range(6,length):
                            observed=tuple(b for b in range(9) if t<lens[b] and (b,t) not in mapping and (b,t)!=(child,6))
                            v=bg(t,observed);em.append([v[x] for x in inv])
                        total+=forward_integer(self.tables,em)*self.window([perm[x] for x in motif])*self.uni[perm[text[child][6]]]/denom
        return total

def key_coefficient(n,state,c):
    f=3;g=n-f;k=state//100;nf=state%100//10;ng=state%10;nx=k-nf-ng
    shuffle=F(math.factorial(k),math.factorial(f)*math.factorial(g)*math.perm(max(f,g),k))*c**k*(1-c)**(min(f,g)-k)
    wf=F(2,n*(f-1))*(1-c);wg=F(2,n*(g-1))*(1-c);wx=c*F(1,n)*(F(1,f)+F(1,g));z=1-f*wx
    return shuffle*F(1,g)**(3-k)*(wf/z)**nf*(wg/z)**ng*(wx/z)**nx/math.comb(n,3)

def key_mass(p,row):
    c=F(threshold(p['c']),Q)
    return sum((int(v)*key_coefficient(p['n'],int(s),c) for s,v in row['coefficients'].items()),F(0))

def split(xs,lens):
    rows=[];a=0
    for n in lens:rows.append(xs[a:a+n]);a+=n
    assert a==len(xs);return rows

def rational_bracket(q,bits=48):
    scale=1<<bits;lo=(q.numerator*scale)//q.denominator
    return [str(F(lo,scale)),str(F(lo+(F(lo,scale)!=q),scale))]
