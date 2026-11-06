"""Sound deleting-only tick/site relaxation for the Noita puzzle family.

OPEN_RELAXATION never asserts a joint schedule, a naming, or plaintext.
"""
from tt1111_model import *

def indices(bits):
    while bits:
        v=bits&-bits;bits-=v;yield v.bit_length()-1

def matching(dom,n,prune=True):
    """Exact naming injection with unused glyphs completing the permutation."""
    owner=[-1]*n;choice=[-1]*n
    def aug(g,seen):
        for x in indices(dom[g]):
            if seen[x]:continue
            seen[x]=True
            if owner[x]<0 or aug(owner[x],seen):owner[x]=g;choice[g]=x;return True
        return False
    for g in sorted(range(n),key=lambda g:dom[g].bit_count()):
        if not aug(g,[False]*n):return None
    if not prune:return dom[:]
    # A nonmatching edge is supported iff it lies on an alternating cycle.
    reach=[(1<<g)|sum(1<<owner[x]for x in indices(dom[g]))for g in range(n)]
    for k in range(n):
        for g in range(n):
            if reach[g]&(1<<k):reach[g]|=reach[k]
    return [sum(1<<x for x in indices(dom[g])if reach[owner[x]]&(1<<g))for g in range(n)]

@lru_cache(4)
def adjacent_tables(model,lengths):
    """Transpose endpoint supports once; bitsets replace a quadratic site loop."""
    m=json.loads(model);out=[]
    for b,h in enumerate(lengths):
        p=charts(m['n'],tuple(m['bank']),m['switch'],b);body=[]
        for t in range(h):
            row=[]
            for k in range(t+1):
                z=o=0
                for a,v in enumerate(m['bank']):
                    x=(v+t+k)%m['n'];x=p[x]if t>=m['switch']else x
                    if a in m['R']:o|=1<<x
                    else:z|=1<<x
                row.append((z,o))
            body.append(row)
        out.append(body)
    return out

class TickTier:
    def __init__(self,m,ct,facts=None,naming=None,prefix=None,cap=15):
        self.start=time.monotonic();self.cap=cap;self.m=m;self.ct=ct;self.n=m['n']
        self.full=(1<<self.n)-1;self.facts={(b,t)for b,row in enumerate(ct)for t in range(len(row))}if facts is None else set(map(tuple,facts))
        self.D=[self.full]*self.n
        if naming is not None:self.D=[1<<naming.index(g)for g in range(self.n)]
        self.by=collections.defaultdict(list)
        for b,t in sorted(self.facts):self.by[ct[b][t]].append((b,t))
        self.h=[max((t for bb,t in self.facts if bb==b),default=-1)+1 for b in range(len(ct))]
        self.Q=[[(1<<(t+1))-1 for t in range(h+1)]for h in self.h]
        self.bits=sorted({int(a in m['R'])for a in range(m['A'])})
        for b,h in enumerate(self.h):
            if self.bits==[0]:self.Q[b]=[1]*(h+1)
            if self.bits==[1]:self.Q[b]=[1<<t for t in range(h+1)]
        self.prefix=prefix
        if prefix:
            for b,row in enumerate(prefix):
                T=0
                for t,a in enumerate(row):
                    self.Q[b][t]&=1<<T
                    self.D[ct[b][t]]&=1<<sites(m,b,t,t+T)[a]
                    T+=int(a in m['R'])
                self.Q[b][len(row)]&=1<<T
        limit=max(self.h,default=0)+1
        tm=tick_masks(m['n'],tuple(m['bank']),tuple(m['R']),max(136,limit))
        self.M=[]
        for b,h in enumerate(self.h):
            p=charts(m['n'],tuple(m['bank']),m['switch'],b);iv=[p.index(x)for x in range(self.n)];body=[]
            for t in range(h):
                mask=(1<<(t+1))-1
                body.append([(tm[((iv[x]if t>=m['switch']else x)-t)%self.n][0]&mask,tm[((iv[x]if t>=m['switch']else x)-t)%self.n][1]&mask)for x in range(self.n)])
            self.M.append(body)
        self.pairs=0;self.adjacencies=0;self.rounds=0;self.failure=None;self.tier='A';self.initial_q=sum(x.bit_count()for row in self.Q for x in row)

    def expired(self):return time.monotonic()-self.start>=self.cap
    def dead(self,kind,**kw):
        self.failure=dict(kind=kind,**kw);return self.result('DEAD')
    def result(self,status):
        return dict(status=status,tier=self.tier,seconds=time.monotonic()-self.start,rounds=self.rounds,pairs=self.pairs,adjacencies=self.adjacencies,failure=self.failure,naming_sum=sum(x.bit_count()for x in self.D),naming_sizes=[x.bit_count()for x in self.D],q_values=sum(x.bit_count()for row in self.Q for x in row),q_initial=self.initial_q,q_widths=[[x.bit_length()-(x&-x).bit_length()+1 if x else 0 for x in row]for row in self.Q],q_counts=[[x.bit_count()for x in row]for row in self.Q])

    def one_pair(self,c,d,same=True):
        """Exact compressed endpoint (q_i,q_j) relation, all other ticks free.

        Row k1 is the bit set of k2 reachable after the rank-forced first tick.
        Union/intersection avoids materializing every integer endpoint pair.
        """
        b,t=c;e,u=d;out=0
        for x in indices(self.D[self.ct[b][t]]):
            z0,z1=self.M[b][t][x];z0&=self.Q[b][t];z1&=self.Q[b][t]
            w0,w1=self.M[e][u][x];second=(w0|w1)&self.Q[e][u]
            if b!=e:okay=bool((z0|z1)and second)
            else:
                assert u>t;gap=u-t-1
                reach=0
                for bit,z in [(0,z0),(1,z1)]:
                    if z:
                        if self.bits==[0]:reach|=z<<bit
                        elif self.bits==[1]:reach|=z<<(bit+gap)
                        else:reach|=dilate(z<<bit,gap)
                okay=bool(reach&second)
            if okay:out|=1<<x
        return out

    def adjacent(self,b,t):
        """Exact adjacent distinct-glyph endpoint supports; other history free."""
        g=self.ct[b][t];h=self.ct[b][t+1];d0=self.D[g];d1=self.D[h];keep0=keep1=0
        if not hasattr(self,'H'):self.H=adjacent_tables(canon(self.m),tuple(self.h))
        for k in indices(self.Q[b][t]):
            for bit,first in enumerate(self.H[b][t][k]):
                nk=k+bit
                if not self.Q[b][t+1]&(1<<nk):continue
                second=self.H[b][t+1][nk][0]|self.H[b][t+1][nk][1]
                first&=d0;second&=d1
                if not first or not second:continue
                keep0|=first if second&(second-1)else first&~second
                keep1|=second if first&(first-1)else second&~first
        return keep0,keep1

    def tier_a(self):
        # All same-glyph pairs, including same-body clock correlation.
        for g,coords in sorted(self.by.items()):
            for c,d in itertools.combinations(coords,2):
                self.pairs+=1;keep=self.one_pair(c,d)
                self.D[g]&=keep
                if not self.D[g]:return self.dead('same_glyph_pair',glyph=g,coordinates=[c,d])
            # Intersect all exact one-glyph paths, stronger than pairwise only.
            # R-empty/all-ranks mutants use the same automaton rather than
            # fact_domain's mixed-bit free-position shortcut.
            if self.bits==[0,1]:
                keep=sum(1<<x for x in fact_domain(self.m,coords));self.D[g]&=keep
                if not self.D[g]:return self.dead('same_glyph_path',glyph=g,coordinates=coords)
            if self.expired():return self.result('UNKNOWN')
        for b,h in enumerate(self.h):
            for t in range(h-1):
                if (b,t)not in self.facts or (b,t+1)not in self.facts or self.ct[b][t]==self.ct[b][t+1]:continue
                self.adjacencies+=1;g=self.ct[b][t];gg=self.ct[b][t+1];k,l=self.adjacent(b,t);self.D[g]&=k;self.D[gg]&=l
                if not self.D[g]or not self.D[gg]:return self.dead('adjacent_distinct',coordinates=[(b,t),(b,t+1)])
            if self.expired():return self.result('UNKNOWN')
        return self.result('OPEN_RELAXATION')

    def solve(self,only_a=False):
        a=self.tier_a()
        self.a_result=a
        if a['status']!='OPEN_RELAXATION'or only_a:return a
        self.tier='B'
        while True:
            if self.expired():return self.result('UNKNOWN')
            self.rounds+=1;changed=False
            for b,h in enumerate(self.h):
                masks=[];F=[1]
                for t in range(h):
                    zero=one=0
                    if (b,t)in self.facts:
                        for x in indices(self.D[self.ct[b][t]]):
                            z,o=self.M[b][t][x];zero|=z;one|=o
                    else:
                        zero=self.Q[b][t]if 0 in self.bits else 0;one=self.Q[b][t]if 1 in self.bits else 0
                    zero&=self.Q[b][t];one&=self.Q[b][t];masks.append((zero,one))
                    F.append(((F[-1]&zero)|((F[-1]&one)<<1))&self.Q[b][t+1])
                    if not F[-1]:return self.dead('no_tick_path',body=b,position=t)
                B=[0]*(h+1);B[h]=self.Q[b][h]
                for t in range(h-1,-1,-1):
                    z,o=masks[t];B[t]=((B[t+1]&z)|((B[t+1]>>1)&o))&self.Q[b][t]
                for t in range(h+1):
                    keep=F[t]&B[t]
                    if keep!=self.Q[b][t]:self.Q[b][t]=keep;changed=True
                for t in range(h):
                    if (b,t)not in self.facts:continue
                    g=self.ct[b][t];keep=0;f0=F[t]&B[t+1];f1=F[t]&(B[t+1]>>1)
                    for x in indices(self.D[g]):
                        z,o=self.M[b][t][x]
                        if z&f0 or o&f1:keep|=1<<x
                    if not keep:return self.dead('empty_glyph',body=b,position=t,glyph=g)
                    if keep!=self.D[g]:self.D[g]=keep;changed=True
            z=matching(self.D,self.n)
            if z is None:return self.dead('Hall')
            if z!=self.D:self.D=z;changed=True
            # Exact adjacent distinctness is also maintained at the fixed point.
            for b,h in enumerate(self.h):
                for t in range(h-1):
                    if (b,t)not in self.facts or (b,t+1)not in self.facts or self.ct[b][t]==self.ct[b][t+1]:continue
                    g=self.ct[b][t];gg=self.ct[b][t+1];k,l=self.adjacent(b,t)
                    if k!=self.D[g]:self.D[g]&=k;changed=True
                    if l!=self.D[gg]:self.D[gg]&=l;changed=True
                    if not self.D[g]or not self.D[gg]:return self.dead('adjacent_distinct',coordinates=[(b,t),(b,t+1)])
                if self.expired():return self.result('UNKNOWN')
            if not changed:return self.result('OPEN_RELAXATION')
