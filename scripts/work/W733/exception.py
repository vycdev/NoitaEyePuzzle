"""Lone 64 pair from the expanded menu. Check names inside 64 only."""
from collections import Counter,defaultdict
from itertools import permutations
from shared import *
import delays
import forward
import recur

def forward_sum(x):
    v=np.asarray(x,dtype='i4')
    z=v.copy()
    for lag,gain in ((11,68),(37,44)):
        z[...,lag:]+=gain*v[...,:-lag]
    return z%82

def inverse_y(row):
    x=[]
    for t,y in enumerate(row):
        x.append((y-(68*x[t-11] if t>=11 else 0)-(44*x[t-37] if t>=37 else 0))%82)
    assert np.array_equal(forward_sum(x),row)
    return x

def fixed(x,dy,d):
    # Direct prefix lookups at each tier, then forward-sum joins.
    out=[]
    prev=None
    for n in TIERS:
        look=defaultdict(list)
        for i,row in enumerate(x[:,:n]): look[row.tobytes()].append(i)
        want=((x[:,:n]+np.array(d[:n],dtype='i4'))%82).astype('u1')
        pairs=sorted((i,j) for j,row in enumerate(want) for i in look.get(row.tobytes(),()))
        if prev is not None: assert set(pairs)<=set(prev)
        prev=pairs
        z=forward_sum(x[:,:n])
        values=forward.records(z)
        rank=values.argsort()
        other=forward.records((z-dy[:n])%82)
        s=values[rank]
        a=s.searchsorted(other)
        b=s.searchsorted(other,side='right')
        assert pairs==sorted((int(i),int(j)) for i in np.flatnonzero(b>a) for j in rank[a[i]:b[i]])
        out.append(len(pairs))
        if not pairs:
            out.extend([0]*(3-len(out)))
            break
    return out

def masks_for(delta,n):
    return [sum(1<<j for j in range(n) if 0<=j-d<n) for d in delta]

def check_side(word,masks):
    domains={}
    for c,M in zip(word,masks):
        v=domains.get(c,M)&M
        if not v: return 0
        domains[c]=v
    # Earliest deadline matching on intervals.
    used=0
    for M in sorted(domains.values(),key=int.bit_length):
        free=M&~used
        if not free: return 1
        used|=free&-free
    return 2

def verify_side(text,starts,d,n):
    # A repeated name must avoid disjoint intervals. Pairwise intersection
    # suffices for intervals, then use an independent augmenting matching.
    codes=np.frombuffer(text,dtype='u1')
    idx=np.array(starts,dtype=np.int32)
    forbidden=[(i,j) for i,di in enumerate(d) for j,dj in enumerate(d) if di-dj>=n]
    for i,j in forbidden:
        idx=idx[codes[idx+i]!=codes[idx+j]]
    feasible=[]
    for t in idx.tolist():
        sets={}
        for c,r in zip(text[t:t+len(d)],d):
            sets.setdefault(c,set(range(n))).intersection_update(range(r,r+n))
        assert all(sets.values())
        match={}
        def add(c,seen):
            for v in sets[c]-seen:
                seen.add(v)
                if v not in match or add(match[v],seen):
                    match[v]=c
                    return True
            return False
        if all(add(c,set()) for c in sets): feasible.append(t)
    return len(idx),feasible

def side(text,starts,d,n):
    masks=masks_for(d,n)
    cnt=Counter()
    feasible=[]
    for i in starts:
        s=check_side(text[i:i+len(d)],masks)
        cnt[s]+=1
        if s==2: feasible.append(i)
    assert (cnt[1]+cnt[2],feasible)==verify_side(text,starts,d,n)
    return [len(starts),cnt[1]+cnt[2],cnt[2]],feasible

def joint(left,right,d,n):
    edges=defaultdict(list)
    for u,v,dt in zip(left,right,d):
        edges[u].append((v,-dt))
        edges[v].append((u,dt))
    seen=set()
    parts=[]
    for seed in edges:
        if seed in seen: continue
        offsets={seed:0}
        todo=[seed]
        while todo:
            u=todo.pop()
            seen.add(u)
            for v,r in edges[u]:
                k=offsets[u]+r
                if v in offsets:
                    if offsets[v]!=k: return False
                else:
                    offsets[v]=k
                    todo.append(v)
        vals=offsets.values()
        if len(set(vals))<len(vals) or max(vals)-min(vals)>=n: return False
        parts.append(sum(1<<(k-min(vals)) for k in vals))
    parts.sort(key=int.bit_length,reverse=True)
    def place(i,used):
        if i==len(parts): return True
        p=parts[i]
        return any(not (used & (p<<s)) and place(i+1,used|(p<<s)) for s in range(n+1-p.bit_length()))
    return place(0,0)

def small():
    rng=random.Random(733)
    count=0
    for n in range(3,8):
        domain=list(permutations(range(n)))
        for rep in range(80):
            left=bytes(rng.randrange(n) for _ in range(12))
            right=bytes(rng.randrange(n) for _ in range(12))
            perm=rng.choice(domain)
            delta=[perm[u]-perm[v] for u,v in zip(left,right)]
            if rep%2: delta[-1]=rng.randrange(1-n,n)
            assert joint(left,right,delta,n)==any(all(p[u]-p[v]==v0 for u,v,v0 in zip(left,right,delta)) for p in domain)
            side(left,[0],delta,n)
            count+=1
    return count

def run_book(text,starts,d):
    a,L=side(text,starts,d,30)
    b,R=side(text,starts,[-v for v in d],30)
    size=len(L)*len(R)
    count=None
    if size<=2000000:
        count=sum(joint(text[i:i+64],text[j:j+64],d,30) for i in L for j in R)
    return dict(left=a,right=b,possible_pairs=size,passing=count)

if __name__=='__main__':
    start=limit()
    controls=small()
    surviving=json.loads((OUT/'delays.json').read_text())['passing']
    assert surviving=={'D9-M-F2U1-pair-31':[[11,68,37,44]]}
    assert delays.shapes()[31][1]==[('FIJ',23),('FIJ',59)]
    Y=eyes()['D9-M-F2U1']
    X={23*j%82 for j in range(30)}
    ds=[inverse_y([(u-v)%82 for u,v in zip(row,Y[4])]) for row in Y]
    packet=next(t for t in range(len(Y[4])) if not any(all((j+row[t])%82 in X for row in ds if t<len(row)) for j in X))
    dy=np.array(Y[0][:len(Y[6])])-np.array(Y[6][:len(Y[0])])
    d=inverse_y((dy%82).tolist())
    delta=[(v*pow(23,-1,82)+41)%82-41 for v in d]
    pair=next((i for i,v in enumerate(delta) if abs(v)>29),len(delta))
    assert pair>=64
    delta=delta[:64]
    seen={}
    named={}
    for lang,src in sources().items():
        text,alpha,idx=src
        if lang=='FI':
            for key in KEYS:
                for u in (23,59):
                    coded=((encode(src,'FIJ',key).astype('i4')*u)%82).astype('u1')
                    named[key+str(u)]=fixed(coded,dy,d)
                    real=(coded[6].astype('i4')-coded[5])%82
                    assert fixed(coded[:24],forward_sum(real),real)[2]>=1
        codes=bytes(map(alpha.index,text))
        slim=codes.replace(bytes([alpha.index(' ')]),b'')
        for tag,body,starts in [('words',codes,idx.tolist()),('all',codes,range(len(codes)-63)),
                                ('slim',slim,range(len(slim)-63))]:
            r=run_book(body,starts,delta)
            print(lang,tag,r,flush=True)
            seen[lang+'-'+tag]=r
    print(packet,pair,named)
    save('exception',dict(packet_first=packet,pair_first_or_end=pair,tiny=controls,fixed=named,books=seen),start)
