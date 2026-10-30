"""Independent reconstruction of frozen key distributions and keyed pull tables."""
import hashlib,json
from source645 import Stream
N=83

def tagged(namespace,*args):
    raw=json.dumps([namespace,*args],separators=(',',':'),ensure_ascii=False).encode()
    return Stream(int.from_bytes(hashlib.sha256(raw).digest()[:4],'little'))
def pairs_to_pull(pairs):
    p=list(range(N))
    for x,y in pairs:p[x],p[y]=p[y],p[x]
    return p
def baseline(trial,A):
    # Read sites are the first random selection in the inherited cycle constructor.
    r=Stream(202610290543+400000000+trial*109)
    read=r.sample(range(N),A)
    t=tagged(109000000,'key',16,3,trial)
    rest=t.shuffle([i for i in range(N) if i not in read]);F=read+rest[:41-A];fs=set(F);B=[i for i in range(N) if i not in fs]
    favorites=t.shuffle(range(N))[:41];favs=set(favorites);deck=[None]*N
    for p,v in zip(t.shuffle(F),favorites):deck[p]=v
    for p,v in zip(t.shuffle(B),[i for i in range(N) if i not in favs]):deck[p]=v
    sf=t.shuffle(F);sb=t.shuffle(B);S=[0]*N
    for p,v in zip(F,sf):S[p]=v
    for p,v in zip(B,sb):S[p]=v
    xf=t.shuffle(F);xb=t.shuffle(B)
    for i in range(41):
        if t.below(10**9)<15673386:S[xf[i]],S[xb[i]]=S[xb[i]],S[xf[i]]
    # The sixteen-action base is rejected before the core-eight draw; its
    # RNG is independent, but the cap and source law still apply.
    base_attempts=[]
    for a in range(A):
        for tries in range(1,10001):
            ps=[]
            for _ in range(16):
                x=t.below(N);cross=t.below(10**9)<15673386
                pool=(B if cross else F) if x in fs else (F if cross else B)
                ys=[y for y in pool if y!=x];ps.append((x,ys[t.below(len(ys))]))
            T=pairs_to_pull(ps)
            if all(S[T[p]]!=read[a] for p in read):break
        else:raise RuntimeError('BASE_KEY_CAP')
        base_attempts.append(tries)
    r=tagged(271000000,'core8',trial);actions=[];tapes=[];attempts=[]
    for a in range(A):
        for tries in range(1,100001):
            ps=[]
            for _ in range(8):
                x=r.below(N);cross=r.below(10**9)<15673386
                pool=(B if cross else F) if x in fs else (F if cross else B)
                ys=[y for y in pool if y!=x];ps.append((x,ys[r.below(len(ys))]))
            T=pairs_to_pull(ps);U=[S[x] for x in T]
            if all(U[p]!=read[a] for p in read):break
        else:raise RuntimeError('CORE_KEY_CAP')
        actions.append(U);tapes.append(ps);attempts.append(tries)
    return {'deck':deck,'read':read,'S':S,'actions':actions,'tapes':tapes,'regionF':F,'regionN':B,'spare':next(i for i in range(N) if i not in read),'guard':True,'kind':'K0','d':0,'attempts':attempts,'base_attempts':base_attempts}
def rail_key(trial,A,deck,namespace=632000000):
    F=list(range(0,82,2));B=[i for i in range(N) if i not in F]
    r=tagged(611000000,'tape','SND',trial,N,A)
    def matching(pool):
        z=r.shuffle(pool);return list(zip(z[::2],z[1::2]))
    matching(F);matching(B) # inherited unused shared draw is part of the stream
    tapes=[];actions=[]
    for a in range(A):
        left=matching(F);right=matching(B)
        left=tagged(namespace,'rail-order',trial,a,0).shuffle(left)
        right=tagged(namespace,'rail-order',trial,a,1).shuffle(right)
        # JS Math.round(20*j/41) has no half-integer ties here.
        order=[];ix=iy=0
        for j in range(1,7):
            take=(20*j*2+41)//82>(20*(j-1)*2+41)//82
            if take:order.append(left[ix]);ix+=1
            else:order.append(right[iy]);iy+=1
        assert ix==3 and iy==3
        T=pairs_to_pull(order);tapes.append(order);actions.append([(p+1)%N for p in T])
    return {'deck':deck[:],'read':F[:A],'S':[(i+1)%N for i in range(N)],'actions':actions,'tapes':tapes,'kind':'RAIL','d':3,'guard':False,'spare':82}
