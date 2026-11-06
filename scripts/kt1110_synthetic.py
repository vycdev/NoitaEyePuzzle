"""Fresh synthetic sources and the unchanged strict1084null law."""
from kt1110_native import *
L=[98,102,117,101,136,123,118,119,113]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
def fork(i,j):
    groups=[(range(9),2),([0,1,2],24),([3,4,5,6,7,8],5),([4,6,7,8],9),([6,7,8],20)]
    return max(f for members,f in groups if i in members and j in members)
TREE=[(i,j,fork(i,j)) for i in range(9) for j in range(i+1,9)]
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(x):
    seen={};return [seen.setdefault(v,len(seen)) for v in x]
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
def init_null():
    global _make_null
    ns=dict(globals());defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},ns)
    defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},ns);_make_null=ns['make_null']
def strict_null(parent,seed):return _make_null(None,parent,seed,truth=None)
def synthetic(M,seed):
    rng=random.Random(seed);n=M['n'];A=M['A'];K=M['K'];deck=list(range(n));rng.shuffle(deck)
    h=[a%2 for a in range(A)] if M['arm']=='P' else [a%K for a in range(A)]
    if M['arm']=='U':rng.shuffle(h)
    # All classes have >=2letters; E1/W1class synchrony never fixes the hidden map.
    eligible=[c for c in range(K) if h.count(c)>=2];assert eligible
    U=actions(M);texts=[[] for _ in L];cards=[deck[:] for _ in L];packet=[[] for _ in L]
    for t in range(max(L)):
        parent=list(range(9))
        def root(b):
            while parent[b]!=b:b=parent[b]
            return b
        for i,j,f in TREE:
            if t<f:parent[root(i)]=root(j)
        if t<49 and MASK[t]:parent[root(0)]=root(1)
        groups=collections.defaultdict(list)
        for b,length in enumerate(L):
            if t<length:groups[root(b)].append(b)
        cls=rng.choice(eligible);emitted={}
        for group in sorted(groups.values(),key=min):
            candidates=list(range(A));rng.shuffle(candidates);selected=None
            for a in candidates:
                if t<49 and any(b in [0,1] for b in group) and h[a]!=cls:continue
                vals={b:cards[b][M['bank'][a]] for b in group}
                if any(packet[b] and vals[b]==packet[b][-1] for b in group):continue
                if any((t==f and i in group and j in emitted and vals[i]==emitted[j]) or (t==f and j in group and i in emitted and vals[j]==emitted[i]) for i,j,f in TREE):continue
                if t<49 and not MASK[t] and any(b in [0,1] for b in group):
                    b=next(b for b in group if b in [0,1]);other=1-b
                    if other in emitted and vals[b]==emitted[other]:continue
                selected=a;break
            assert selected is not None,('FROZEN_SYNTHETIC_SOURCE_NO_SUPPORT',M,seed,t,group)
            a=selected
            for b in group:
                texts[b].append(a);g=cards[b][M['bank'][a]];packet[b].append(g);emitted[b]=g
                cards[b]=[cards[b][x] for x in U[h[a]]]
    assert encrypt(M,texts,deck,h)==packet
    assert all(lcp(packet[i],packet[j])==f for i,j,f in TREE)
    assert [a==b for a,b in zip(packet[0][:49],packet[1][:49])]==MASK
    assert not any(a==b for row in packet for a,b in zip(row,row[1:]))
    return dict(seed=seed,model=M,naming=deck,h=h,plaintext=texts,ciphertext=packet,source_law='Synthetic uniformly shuffled admissible local ranks;933forks/mask/no-doubles. E1/W1class-synchronous first49. Not prose, no owner-gate credit.')
