"""Literal sparse-action deck puzzle checker, independent of the native circuit.

Every map and naming is allowed in arm U. OPEN is only a necessary relaxation.
"""
from kt1110_common import *
def model(n=83,A=27,m=3,s=0,edges=((1,4),(2,3)),arm='U',name='custom'):
    return dict(n=n,A=A,m=m,s=s,bank=[(m*a+s)%n for a in range(A)],edges=[list(e) for e in edges],K=1+len(edges),arm=arm,name=name)
def actions(M):
    n=M['n'];C=[(x+1)%n for x in range(n)];out=[C]
    for p,q in M['edges']:
        out.append([q if z==p else p if z==q else z for z in C])
    return out
def encrypt(M,text,deck,h):
    out=[];U=actions(M)
    for row in text:
        D=list(deck);ct=[]
        for a in row:
            ct.append(D[M['bank'][a]])
            D=[D[x] for x in U[h[a]]]
        out.append(ct)
    return out
def decode(M,packet,deck,h):
    U=actions(M);inv={x:a for a,x in enumerate(M['bank'])};out=[]
    for row in packet:
        D=list(deck);text=[]
        for g in row:
            site=D.index(g)
            if site not in inv:return None
            a=inv[site];text.append(a);D=[D[x] for x in U[h[a]]]
        out.append(text)
    return out
def exact(M,packet):
    """Every initial naming and every fixed letter map, with exact deterministic decode."""
    n=M['n'];A=M['A'];K=M['K'];legal=0;classes=set();maps=set()
    hs=list(itertools.product(range(K),repeat=A)) if M['arm']=='U' else [tuple(a%2 for a in range(A))]
    for D in itertools.permutations(range(n)):
        for h in hs:
            text=decode(M,packet,D,h)
            if text is not None:legal+=1;classes.add(tuple(map(tuple,text)));maps.add(h)
    return dict(keys=legal,classes=classes,maps=maps)
def unary(M,length):
    n=M['n'];paths=[1<<s for s in range(n)];U=actions(M);out=[]
    # Literal right-action paths, no rotating-coordinate or endpoint formula.
    for t in range(length):
        possible=0
        for s in M['bank']:possible|=paths[s]
        out.append(possible)
        paths=[__import__('functools').reduce(int.__or__,(paths[u[s]] for u in U),0) for s in range(n)]
    return out
def hall(dom):
    n=len(dom);owner=[-1]*n
    def aug(g,seen):
        bits=dom[g]
        while bits:
            bit=bits&-bits;bits-=bit;s=bit.bit_length()-1
            if s in seen:continue
            seen.add(s)
            if owner[s]<0 or aug(owner[s],seen):owner[s]=g;return True
        return False
    for g in sorted(range(n),key=lambda g:dom[g].bit_count()):
        seen=set()
        if not aug(g,seen):
            gs=sorted({g}|{owner[s] for s in seen if owner[s]>=0});union=0
            for h in gs:union|=dom[h]
            assert union.bit_count()<len(gs)
            return dict(glyphs=gs,site_union=str(union),glyph_count=len(gs),site_count=union.bit_count())
    return None
def matching(dom):
    n=len(dom);owner=[-1]*n
    def aug(g,seen):
        for s in range(n):
            if not dom[g]&(1<<s) or seen[s]:continue
            seen[s]=True
            if owner[s]<0 or aug(owner[s],seen):owner[s]=g;return True
        return False
    for g in sorted(range(n),key=lambda g:dom[g].bit_count()):
        if not aug(g,[False]*n):return None
    adjacency=[set([g])|{owner[s] for s in range(n) if dom[g]&(1<<s)} for g in range(n)]
    for k in range(n):
        for g in range(n):
            if k in adjacency[g]:adjacency[g].update(adjacency[k])
    return [sum(1<<s for s in range(n) if dom[g]&(1<<s) and g in adjacency[owner[s]]) for g in range(n)]
def tier_a(M,packet):
    B=unary(M,max(map(len,packet)));ALL=(1<<M['n'])-1;dom=[ALL]*M['n'];seen=collections.defaultdict(list)
    for b,row in enumerate(packet):
        for t,g in enumerate(row):
            d=B[t]
            for bb,tt in seen[g]:
                if not d&B[tt]:return dict(status='DEAD',tier=1,kind='pair',facts=[[bb,tt,g],[b,t,g]],sets=[str(B[tt]),str(d)])
            seen[g].append((b,t));dom[g]&=d
            if not dom[g]:return dict(status='DEAD',tier=2,kind='intersection',facts=[[bb,tt,g] for bb,tt in seen[g]])
    return dict(status='OPEN',domains=dom,origin_sizes=[b.bit_count() for b in B])
class Domains:
    def __init__(self,M,packet,facts=None):
        self.M=M;self.packet=packet;n=M['n'];A=M['A'];K=M['K'];U=actions(M)
        self.v=[1<<s for s in range(n)];self.names=[(1<<n)-1]*n;self.obs=[];self.gates=[];self.positions={}
        # Construct literal D <- D composed U, sharing deterministic reset prefixes.
        affected=[s for s in range(n) if len({u[s] for u in U})>1]
        root=dict(state=list(range(n)),children={})
        for b,row in enumerate(packet):
            node=root
            for t,g in enumerate(row):
                if g not in node['children']:
                    oi=len(self.obs);self.obs.append(dict(g=g,refs=[node['state'][s] for s in M['bank']],letters=(1<<A)-1,acts=(1<<K)-1,active=False,positions=[]))
                    old=node['state'];state=[old[s] for s in U[0]];dest=[];sources=[]
                    for s in affected:
                        refs=[old[u[s]] for u in U];value=0
                        for r in refs:value|=self.v[r]
                        dest.append(len(self.v));sources.append(refs);state[s]=len(self.v);self.v.append(value)
                    self.gates.append((oi,dest,sources));node['children'][g]=dict(state=state,children={},oi=oi)
                node=node['children'][g];oi=node['oi'];self.positions[b,t]=oi;o=self.obs[oi];o['positions'].append([b,t]);o['active']|=facts is None or (b,t) in facts
        self.rounds=0
    def solve(self):
        M=self.M;K=M['K'];A=M['A'];classes=[sum(1<<a for a in range(A) if a%2==j) for j in range(K)]
        while True:
            self.rounds+=1;changed=False
            def put(i,value):
                nonlocal changed
                value&=self.v[i]
                if value!=self.v[i]:self.v[i]=value;changed=True
                return bool(value)
            for oi,dest,sources in self.gates:
                o=self.obs[oi];allowed=0
                for c in range(K):
                    if not o['acts']&(1<<c):continue
                    if M['arm']=='P' and not o['letters']&classes[c]:continue
                    if all(self.v[d]&self.v[refs[c]] for d,refs in zip(dest,sources)):allowed|=1<<c
                if not allowed:return self.result('DEAD',3,['action',oi])
                if allowed!=o['acts']:o['acts']=allowed;changed=True
                if M['arm']=='P':
                    mask=0
                    for c in range(K):
                        if allowed&(1<<c):mask|=classes[c]
                    new=o['letters']&mask
                    if new!=o['letters']:o['letters']=new;changed=True
                updates={}
                for d,refs in zip(dest,sources):
                    value=0
                    for c,r in enumerate(refs):
                        if allowed&(1<<c):
                            v=self.v[d]&self.v[r];value|=v
                            # Unselected input components must stay unrestricted.
                            updates.setdefault(r,0)
                    updates[d]=value
                inputs={r for refs in sources for r in refs}
                for r in inputs:
                    keep=0
                    for c in range(K):
                        if not allowed&(1<<c):continue
                        selected=[d for d,refs in zip(dest,sources) if refs[c]==r]
                        support=self.v[r]
                        for d in selected:support&=self.v[d]
                        keep|=support
                    updates[r]=keep
                for i,value in updates.items():
                    if not put(i,value):return self.result('DEAD',3,['origin',i])
            for oi,o in enumerate(self.obs):
                if not o['active']:continue
                keep=0;sites=0;refs=set()
                for a in range(A):
                    if not o['letters']&(1<<a):continue
                    r=o['refs'][a];support=self.v[r]&self.names[o['g']]
                    if support:keep|=1<<a;sites|=support;refs.add(r)
                if not keep:return self.result('DEAD',3,['observation',oi])
                if keep!=o['letters']:o['letters']=keep;changed=True
                if sites!=self.names[o['g']]:self.names[o['g']]=sites;changed=True
                if len(refs)==1 and not put(next(iter(refs)),sites):return self.result('DEAD',3,['selected_origin',oi])
            new=matching(self.names)
            if new is None:return self.result('DEAD',4,['Hall'])
            if new!=self.names:self.names=new;changed=True
            if not changed:return self.result('OPEN',0,None)
    def result(self,status,tier,failure):return dict(status=status,tier=tier,rounds=self.rounds,failure=failure,naming_sum=sum(v.bit_count() for v in self.names))
