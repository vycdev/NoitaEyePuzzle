"""Independent reconstruction, authored before opening any 780 scientific code.

Words: 777 catalogue right-action equation and support recipe; 780 note slip
bank and SB3L rule; published passage/site receipts. No 780 imports.
"""
import ctypes as C
from collections import Counter,defaultdict
from itertools import combinations
from common784 import *
L=[98,102,117,101,136,123,118,119,113]
OFF=[sum(L[:i]) for i in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20]
class Union:
    def __init__(self,n=1027):self.p=list(range(n))
    def find(self,x):
        while x!=self.p[x]:self.p[x]=self.p[self.p[x]];x=self.p[x]
        return x
    def join(self,a,b):
        a,b=self.find(a),self.find(b)
        if a!=b:self.p[max(a,b)]=min(a,b)
    def groups(self):
        d=defaultdict(list)
        for a in range(len(self.p)):d[self.find(a)].append(a)
        return list(d.values())
def geometry(q,A):
    assert q in range(2,7)
    x=[2*r+r//q for r in range(41) if 2*r+r//q<40]
    y=[p for p in range(41) if p not in x]
    bank=[p+c for p in x for c in (0,41)][:A]
    assert len(bank)==A and not set(x)&{(p+1)%41 for p in x}
    return dict(X_local=x,Y_local=y,bank=bank,X_support=[p+c for c in (0,41) for p in x[4:11]],Y_support=[p+c for c in (0,41) for p in y[4:10]]+[82])
def encode(body,key):
    deck=list(key['deck']);q=[-1]*key.get('d',0);out=[];A=len(key['actions']);kind=key.get('kind',0)
    if isinstance(kind,str):kind=1 if kind=='RAIL' else 2 if kind=='IRREG' else 0
    for a in body:
        shift=sum(x+1 for x in q if x>=0)
        site=2*((a+shift)%41) if kind==1 else key['read'][(a+shift)%A] if kind==2 else key['read'][a]
        out.append(deck[site]);old=q.pop(0) if q else a
        u=key['S'] if old<0 else key['actions'][old]
        deck=[deck[p] for p in u]
        if key.get('d',0):q.append(a)
    return out
def decode(body,key):
    # Labels move through inverse slot actions, separate from deck pulls above.
    pos=[0]*83
    for p,c in enumerate(key['deck']):pos[c]=p
    A=len(key['actions']);d=key.get('d',0);q=[-1]*d;kind=key.get('kind',0)
    if isinstance(kind,str):kind=1 if kind=='RAIL' else 2 if kind=='IRREG' else 0
    invs=[]
    for u in key['actions']+[key['S']]:
        v=[0]*83
        for p,z in enumerate(u):v[z]=p
        invs.append(v)
    out=[]
    for c in body:
        sh=sum(z+1 for z in q if z>=0)
        if kind==1:
            a=next((a for a in range(A) if 2*((a+sh)%41)==pos[c]),None)
        elif kind==2:
            z=key['read'].index(pos[c]);a=(z-sh)%A
        else:a=key['read'].index(pos[c])
        assert a is not None
        old=q.pop(0) if d else a;u=invs[A if old<0 else old]
        pos=[u[p] for p in pos];out.append(a)
        if d:q.append(a)
    return out
def prefix_tree():
    with (OLD/'main/sources.jsonl').open() as f:s=json.loads(next(f))['pt']
    return [(i,j,next((t for t,(a,b) in enumerate(zip(s[i],s[j])) if a!=b),min(L[i],L[j]))) for i,j in combinations(range(9),2)]
TREE=prefix_tree();FORK={(i,j):f for i,j,f in TREE}
def merged_passages(passages):
    gs=defaultdict(list)
    for h in passages:gs[h['i'],h['j'],h['offset']].append((h['start'],h['end']))
    out=[]
    for (i,j,d),intervals in sorted(gs.items()):
        cur=None
        for a,b in sorted(intervals):
            if cur is not None and a<cur[1]:cur[1]=max(cur[1],b)
            else:
                if cur is not None:out.append((i,j,d,*cur))
                cur=[a,b]
        if cur is not None:out.append((i,j,d,*cur))
    return out
def sb3l_plan():
    rec=read(ROOT/'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json')
    wins=merged_passages(rec['passages'])
    mapedges=[]
    for h in rec['passages']:
        mapedges += [(OFF[h['i']]+t,OFF[h['j']]+t+h['offset']) for t in range(h['start'],h['end'])]
    for i,j,d,s,e in wins:
        if (i,j,d,s,e)==(7,8,-2,67,102):continue
        mapedges += [(OFF[i]+s-k,OFF[j]+s+d-k) for k in (1,2,3)]
    base=[tuple(h) for h in read(ROOT/'results/eye_return_ties_20261030/SITES.json')['all_sites'] if h[2]-FORK[tuple(h[:2])]<=32]
    wanted=set()
    for i,j,t in base:
        if t-FORK[i,j]<4:continue
        wanted.update((i,j,x) for x in range(max(FORK[i,j]+1,t-3),t+1))
    anchors=[h for h in base if h[2]-FORK[h[:2]]>=4]
    order=anchors+sorted(wanted-set(anchors));selected=[];removed=[]
    def build(xs):
        u=Union()
        for a,b in mapedges:u.join(a,b)
        for i,j,f in TREE:
            for t in range(f):u.join(OFF[i]+t,OFF[j]+t)
        for i,j,t in xs:u.join(OFF[i]+t,OFF[j]+t)
        return u
    for h in order:
        u=build(selected+[h]);why=None
        for i,j,f in TREE:
            if u.find(OFF[i]+f)==u.find(OFF[j]+f):why='CONFLICT';break
            run=0
            for t in range(f+1,min(L[i],L[j])):
                run=run+1 if u.find(OFF[i]+t)==u.find(OFF[j]+t) else 0
                if run>=24:why='RUN24';break
            if why:break
        if why:removed.append({'site':h,'reason':why})
        else:selected.append(h)
    return dict(windows=wins,mapedges=mapedges,sites=selected,loss=removed,wanted=len(set(order)),groups=build(selected).groups())
def returns(S):
    lag=[0]*64;opp=[0]*64;events=[set() for _ in range(5)];ranks=[Union(9) for _ in range(64)]
    ids={};nodes=[]
    for s in S:
        prev=-1;ns=[]
        for c in s:
            z=(prev,c)
            if z not in ids:ids[z]=len(ids)
            prev=ids[z];ns.append(prev)
        nodes.append(ns)
    for i,j in combinations(range(9),2):
        f=next((t for t,(a,b) in enumerate(zip(S[i],S[j])) if a!=b),min(L[i],L[j]))
        for g in range(1,65):
            t=f+g
            if t>=min(L[i],L[j]):break
            opp[g-1]+=1
            if S[i][t]==S[j][t]:
                lag[g-1]+=1;k=0 if g<=4 else 1 if g<=8 else 2 if g<=16 else 3 if g<=32 else 4
                events[k].add(tuple(sorted((nodes[i][t],nodes[j][t]))))
    bins=[sum(lag[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32),(32,64)]]
    s=sum(lag[:32]);gaps=[sum(s[t]==s[t+g] for s in S for t in range(len(s)-g)) for g in range(2,65)]
    omega=sum(gaps[1:11:2])/sum(gaps[:11]) if sum(gaps[:11]) else None
    return dict(lag=lag,opportunities=opp,bins=bins,event_bins=list(map(len,events)),S2=s,E8=sum(lag[:8])/s if s else None,gap_counts=gaps[:11],gaps64=gaps,gaps_total64=sum(gaps),Omega=omega,doubles=sum(a==b for s in S for a,b in zip(s,s[1:])))
class Hit(C.Structure):_fields_=[(x,C.c_int) for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
def detect(S):
    lib=C.CDLL(str(G/'independent784_repaired.dylib'));lib.discover784.argtypes=[C.POINTER(C.c_int),C.POINTER(Hit),C.c_int]
    hs=(Hit*4096)();a=(C.c_int*1027)(*sum(S,[]));n=lib.discover784(a,hs,4096);assert n>=0
    return hs,n
def graph(S):
    hs,n=detect(S);u=Union();windows=[]
    for h in hs[:n]:
        windows.append(dict(i=h.i,j=h.j,offset=h.d,start=h.s,end=h.t))
        for t in range(h.n):u.join(OFF[h.i]+h.s+t,OFF[h.j]+h.u+t)
    sizes=sorted(len(g) for g in u.groups() if len(g)>1)
    return dict(R=sum(sizes),J=len(sizes),M=len(merged_passages(windows)),largest=max(sizes,default=1),n5=sizes.count(5),component_sizes=sizes,passages=n,windows=windows)
