"""Independent conditioned English-window source; no Eye input or menu."""
from rt1037_common import *
from rt1037_physical import encrypt
import random

LENGTHS=[98,102,117,101,136,123,118,119,113]
SHAPE=[24,24,24,5,9,5,20,20,20]
# Fixed synthetic equality/fork template, authenticated from the exposed992
# source fixture, rather than any actual puzzle ciphertext.
OPENINGS=[[0,1,24],[0,2,24],[0,3,2],[0,4,2],[0,5,2],[0,6,2],[0,7,2],[0,8,2],
 [1,2,24],[1,3,2],[1,4,2],[1,5,2],[1,6,2],[1,7,2],[1,8,2],
 [2,3,2],[2,4,2],[2,5,2],[2,6,2],[2,7,2],[2,8,2],
 [3,4,5],[3,5,5],[3,6,5],[3,7,5],[3,8,5],[4,5,5],[4,6,9],[4,7,9],[4,8,9],
 [5,6,5],[5,7,5],[5,8,5],[6,7,20],[6,8,20],[7,8,20]]
PASSAGES=[[0,28,1,31,34],[0,28,2,34,34],[1,31,2,34,34],
 [0,64,1,67,34],[0,64,2,70,34],[1,67,2,70,34],
 [3,28,4,31,34],[3,28,5,34,34],[3,28,6,37,34],[3,28,7,40,34],
 [4,31,5,34,34],[4,31,6,37,34],[4,31,7,40,34],
 [5,34,6,37,34],[5,34,7,40,34],[6,37,7,40,34],[5,78,8,39,34],[3,65,8,73,34]]

def source(bookpath,seed):
    rng=random.Random(seed);book=Path(bookpath).read_text();alphabet='abcdefghijklmnopqrstuvwxyz '
    stream=[alphabet.index(c) for c in book]
    off=[sum(LENGTHS[:b]) for b in range(9)];total=sum(LENGTHS)
    parent=list(range(total))
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def union(x,y):parent[root(y)]=root(x)
    for i,j,k in OPENINGS:
        for t in range(k):union(off[i]+t,off[j]+t)
    for i,s,j,t,n in PASSAGES:
        for k in range(n):union(off[i]+s+k,off[j]+t+k)
    roots=[root(x) for x in range(total)]
    succ={x:set() for x in roots};pred={x:set() for x in roots};different={x:set() for x in roots}
    def differ(x,y):
        assert x!=y,'inconsistent equality/inequality template'
        different[x].add(y);different[y].add(x)
    for b,length in enumerate(LENGTHS):
        for t in range(length-1):
            x,y=roots[off[b]+t:off[b]+t+2];succ[x].add(y);pred[y].add(x);differ(x,y)
    for i,j,k in OPENINGS:differ(roots[off[i]+k],roots[off[j]+k])
    nxt={x:next(iter(y)) for x,y in succ.items() if len(y)==1 and len(pred[next(iter(y))])==1}
    before={y:x for x,y in nxt.items()};chains=[];seen=set()
    for x in sorted(set(roots)):
        if x in before:continue
        chain=[]
        while x not in seen:
            chain.append(x);seen.add(x)
            if x not in nxt:break
            x=nxt[x]
        chains.append(chain)
    assert seen==set(roots),'unexpected equality-chain cycle'
    # Longest chains first; root-ID tie break is fixed, never language selected.
    chains.sort(key=lambda c:(-len(c),c[0]));assigned={};windows=[]
    for chain in chains:
        for attempt in range(100000):
            offset=rng.randrange(len(stream)-len(chain)+1);chunk=stream[offset:offset+len(chain)]
            proposed=dict(zip(chain,chunk));valid=True
            for r,a in proposed.items():
                for neighbor in different[r]:
                    v=proposed.get(neighbor,assigned.get(neighbor))
                    if v is not None and v==a:valid=False;break
                if not valid:break
            if valid:break
        else:raise RuntimeError('public source window constraints exhausted')
        assigned.update(proposed);windows.append(dict(root=chain[0],length=len(chain),offset=offset,attempts=attempt+1))
    texts=[[assigned[r] for r in roots[o:o+n]] for o,n in zip(off,LENGTHS)]
    assert all(a!=b for text in texts for a,b in zip(text,text[1:]))
    for i,j,k in OPENINGS:
        assert texts[i][:k]==texts[j][:k] and texts[i][k]!=texts[j][k]
    for i,s,j,t,n in PASSAGES:assert texts[i][s:s+n]==texts[j][t:t+n]
    return texts,dict(seed=seed,book=pin(bookpath),windows=windows,chains=len(chains),
                      opening_relations=len(OPENINGS),copied_passages=len(PASSAGES),conditioned_windows=True)

def plant(bookpath,seed):
    text,meta=source(bookpath,seed);rng=random.Random(seed+100000)
    word=[rng.randrange(27) for _ in range(4)];q=list(range(83));rng.shuffle(q)
    cipher=encrypt(text,word,q)
    packet=dict(n=83,a=27,cipher=cipher,crib=[t[:k] for t,k in zip(text,SHAPE)],
                domains=[list(range(27))]*4,q=[-1]*83)
    answer=dict(w=word,q=q,text=text,source=meta)
    return packet,answer
