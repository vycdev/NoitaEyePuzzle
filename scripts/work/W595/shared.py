from bounds import *
from verify import native_cuts,check_padding
from itertools import product
from words import literal

def classify():
    start=time.monotonic()
    b=physical_bodies()
    raw=subprocess.check_output([BULK/'shared',BULK/'arm1'],input=''.join(' '.join(map(str,[len(w),*w]))+'\n' for w in b).encode())
    (BULK/'shared.bin').write_bytes(raw)
    save('shared_menu',dict(counts=Counter(raw),sha=hashlib.sha256(raw).hexdigest(),
                            seconds=time.monotonic()-start))

def legal(w,L):
    return all(not z or max(Counter(z).values())<=2 for z in (w[i:i+L] for i in range(0,len(w),L)))

def common(words,row,state):
    L=2*len(row)
    for cut in range(L):
        h=L-cut
        if not all(legal(w[h:],L) for w in words):continue
        fronts=[Counter(w[:h]) for w in words]
        if any(max(c.values(),default=0)>2 for c in fronts):continue
        pool=Counter(row*2)
        def fill(counts):
            free=list((pool-counts).elements())
            return free[:cut]
        if state:
            most=Counter()
            for c in fronts:most|=c
            front=fill(most)
            if len(front)<cut:continue
            prefixes=[front]*len(words)
        else:prefixes=[fill(c) for c in fronts]
        out=[]
        for prefix,w in zip(prefixes,words):
            v=prefix+list(w)
            blocks=[v[i:i+L] for i in range(0,len(v),L)] or [[]]
            blocks[-1]+=list((pool-Counter(blocks[-1])).elements())
            assert all(Counter(b)==pool for b in blocks)
            out.append([cut,blocks])
        return out

def tiny():
    t=time.monotonic()
    row=[0,1,2]
    oracle=literal(3,2)
    # Pad the head with every missing multiset and test the resulting
    # zero-cut stream directly. For short words use the literal shuffle table.
    starts=[p for p in product(range(3),repeat=3) if sum(p)<6]
    data={}
    for n in range(5):
        for w in product(row,repeat=n):
            valid=set()
            for p in starts:
                front=[x for x,v in enumerate(p) for _ in range(v)]
                z=tuple(front)+w
                if (bool(oracle[z]&1) if len(z)<=8 else legal(z,6)):valid.add(p)
            data[w]=valid
    counts=Counter()
    for a,b in product(data,repeat=2):
        f=bool(oracle[a]&oracle[b])
        s=bool(data[a]&data[b])
        assert bool(common([a,b],row,False))==f
        assert bool(common([a,b],row,True))==s
        counts[str(int(f))+str(int(s))]+=1
    save('shared_tiny',dict(counts=counts,seconds=time.monotonic()-t))

def find(codes,cert,goal,state):
    denom=cert['denominator']
    with open(BULK/'shared_rows','wb') as f:codes.tofile(f)
    inp=' '.join(map(str,[denom,595,5000,*cert['weights']]))
    lines=subprocess.check_output([BULK/'pack',BULK/'shared_rows',str(goal)],input=inp.encode()).decode().splitlines()
    print(goal,lines[0],flush=True)
    if not lines[0].startswith('1 '):return dict(attempt=lines[0])
    cover=[list(map(int,l.split())) for l in lines[1:]]
    b=csv_bodies()
    verify(b,cover,True,target=goal)
    padded=[common([[a for a in w if a in row] for w in b],row,state) for row in cover]
    check_padding(b,cover,padded)
    return dict(cover=cover,padded=padded,attempt=lines[0])

def main(state):
    t=time.monotonic()
    codes=np.fromfile(BULK/'arm1',dtype='<u8')
    flags=np.fromfile(BULK/'shared.bin',dtype=np.uint8)
    codes=codes[flags>int(state)]
    rows=np.column_stack([((codes>>k)&127).astype(np.uint8) for k in (0,7,14,21,28)])
    cost=np.ones(len(rows),dtype=np.int64)
    active=rows[:,2]==0
    active[np.random.default_rng(595).integers(len(rows),size=2000)]=True
    cert,slack=price(rows,cost,False,active)
    print(state,len(rows),cert,flush=True)
    out=dict(cert=cert,rows=len(rows),sizes=stats(codes.tolist()))
    for goal in sorted({cert['lower'],max(27,cert['lower'])}):
        out[goal]=find(codes,cert,goal,state)
        out['seconds']=time.monotonic()-t
        save('shared'+str(int(state)),out)
if __name__=='__main__':
    for op in sys.argv[1:]:
        if op=='menu':classify()
        elif op=='tiny':tiny()
        else:main(int(op))
