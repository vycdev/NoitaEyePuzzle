from verify import *
from profiles import profiles,lengths
from counts import universal
from itertools import product

def test(b,cover,state):
    assert all(1<=len(r)<=5 for r in cover)
    assert sorted(sum(cover,[]))==list(range(83))
    for row in cover:
        zeros=[0]*len(row)
        allowed=set()
        for v in product(range(3),repeat=len(row)):
            if sum(v)==2*len(row):continue
            for w in b:
                a=list(v)
                for x in w:
                    if x in row:
                        i=row.index(x)
                        a[i]+=1
                        if a[i]>2:break
                        if sum(a)==2*len(row):a=zeros.copy()
                else:continue
                break
            else:
                allowed.add(v)
                break
        assert bool(allowed)==state

def run():
    t=time.monotonic()
    b=csv_bodies()
    flags=np.fromfile(BULK/'shared.bin',dtype=np.uint8)
    assert hashlib.sha256(flags).hexdigest()==load('shared_replay')['sha']
    data={}
    for state in [0,1]:
        res=load('shared'+str(state))
        y=np.array([0,*res['cert']['weights']])
        codes=np.fromfile(BULK/'arm1',dtype='<u8')[flags>state]
        assert len(codes)==res['rows']
        cap=int(sum(y[(codes>>s)&127] for s in (28,21,14,7,0)).max())
        n=res['cert']['lower']
        assert sum(y)>(n-1)*cap
        data[state]=dict(total=int(sum(y)),cap=cap,minimum=n)
        for k in sorted({n,max(n,27)}):
            w=res[str(k)]
            assert len(w['cover'])==k
            check_padding(b,w['cover'],w['padded'])
            for row,ps in zip(w['cover'],w['padded']):
                assert len(set(cut for cut,_ in ps))==1
                if state:assert len(set(tuple(blocks[0][:cut]) for cut,blocks in ps))==1
            assert all(set.intersection(*cuts) for cuts in native_cuts(b,w['cover']))
            if state:test(b,w['cover'],True)
    y=load('shared1')['cert']['weights']
    heavy=[i for i,w in enumerate(y) if w]
    assert len(heavy)==38
    for a,c in combinations(heavy,2):
        for left,right in product(range(3),repeat=2):
            prefix=[a]*left+[c]*right
            if len(prefix)==4:continue
            assert any(not pads(prefix+list(w),[a,c],False) for w in b)
    save('shared_audit',dict(certs=data,clique=heavy,seconds=time.monotonic()-t))
    print(data)

def size_check():
    start=time.monotonic()
    b=csv_bodies()
    cases=load('complete_shapes')['records']
    expected=set(profiles())
    counts=Counter()
    from shared import common
    padded_projections=0
    for p,w,f,u in cases:
        expected.remove(tuple(p))
        if w or f:
            assert sorted(map(len,w or f))==lengths(p)
            allcuts=native_cuts(b,w or f)
            assert all(all(c) for c in allcuts)
            counts['free']+=1
            if w:
                assert all(set.intersection(*c) for c in allcuts)
                blocks=[common([[a for a in v if a in row] for v in b],row,False) for row in w]
                assert all(len(set(c for c,_ in group))==1 for group in blocks)
                check_padding(b,w,blocks)
                padded_projections+=9*len(w)
                counts['shared']+=1
        if u:
            assert sorted(map(len,u))==lengths(p)
            assert sorted(sum(u,[]))==list(range(83))
            assert all(universal([v.count(x) for x in row],True) for row in u for v in b)
            counts['universal']+=1
    assert not expected
    print(counts)
    save('profile_audit',dict(counts=counts,padded=padded_projections,seconds=time.monotonic()-start))

if __name__=='__main__':
    if 'size' in sys.argv:size_check()
    else:run()
