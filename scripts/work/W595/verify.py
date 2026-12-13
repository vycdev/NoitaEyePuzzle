"""Read-only certificate replay except for the compact audit receipt."""
from common import *
from itertools import combinations
import numpy as np

def load(key):
    return read_json(OUT/(key+'.json'))

def native_cuts(bodies,cover,t=2):
    # Rebuild each admissible phase by requiring a boundary inside every
    # (tickets+1)-occurrence interval, regardless of partial-block lengths.
    assert sorted(sum(cover,[]))==list(range(83))
    assert all(1<=len(row)<=5 for row in cover)
    out=[]
    for row in cover:
        L=t*len(row)
        allowed=[]
        for w in bodies:
            loc={a:[] for a in row}
            n=0
            for a in w:
                if a in loc:
                    loc[a].append(n)
                    n+=1
            phases=set(range(L))
            for ix in loc.values():
                for i,j in zip(ix,ix[t:]):
                    phases&={-r%L for r in range(i+1,j+1)}
            allowed.append(phases)
        out.append(allowed)
    return out

def check_padding(b,cover,p,t=2):
    assert len(cover)==len(p)
    for row,blocks in zip(cover,p):
        assert len(blocks)==9
        for w,(cut,padded) in zip(b,blocks):
            observed=[x for x in w if x in row]
            assert 0<=cut<len(row)*t
            assert all(Counter(block)==Counter(row*t) for block in padded)
            assert sum(padded,[])[cut:cut+len(observed)]==observed

def check_inputs():
    from solve import planted
    b=physical_bodies()
    assert b==csv_bodies() and signature(b)==load('arm1')['body']
    data=load('plants')
    assert len(data)==24
    for i,rec in enumerate(data):
        w,pl=planted(rec['seed'],rec['free'])
        assert rec['digest']==signature(w) and pl==rec['planted']
        for cover in (pl,rec['cover']):
            assert len(cover)==27
            assert all(c and (rec['free'] or 0 in c) for row in native_cuts(w,cover) for c in row)
    for name in ['arm1','free17','bound_zero','residual_groups3','target_pools4']:
        rec=load(name)
        check_padding(b,rec['cover'],rec['padded'])
        cuts=native_cuts(b,rec['cover'])
        assert all(c for p in cuts for c in p)
        if name=='bound_zero':assert all(0 in c for p in cuts for c in p)
        if name=='target_pools4':assert sum(any(0 not in c for c in p) for p in cuts)==4
        if name=='residual_groups3':
            ss=native_cuts(b,rec['cover'],1)
            assert sorted(len(row) for row,cut in zip(rec['cover'],ss) if not all(cut))==[5,5,5]
    return b

def counts_check(b):
    cert=load('counts')
    for f in (0,1):
        u=cert[f'universal{f}']
        forced=[a for a in range(83) if any(w.count(a)>(4 if f else 2) for w in b)]
        assert forced==u['forced']
        assert len(forced)+(83-len(forced)+4)//5==len(u['cover'])
        assert all(c for row in native_cuts(b,u['cover']) for c in row)
        for group in u['cover']:
            if len(group)>1:
                assert not set(group)&set(forced)
                if len(group)>2:assert all(sum(w.count(a)>2 for a in group)<=1 for w in b)
    # A complete zero-start double block consumes two of each. Test every
    # candidate by dividing the total word into as many blocks as possible.
    w=cert['possible0']['weights']
    c=[[v.count(i) for v in b] for i in range(83)]
    def test(row):
        for j in range(9):
            counts=[c[i][j] for i in row]
            # q full blocks then remainder, allowing an exactly full last block
            q=sum(counts)//(2*len(row))
            if any(not 2*q<=x<=2*q+2 for x in counts):return False
        return True
    layer={(i,) for i in range(83)}
    cnt=0
    maximum=0
    for size in range(1,6):
        cnt+=len(layer)
        maximum=max(maximum,max(sum(w[a] for a in row) for row in layer))
        if size<5:
            layer={(i,*r) for r in layer for i in range(r[0])
                   if all((i,*r[:j],*r[j+1:]) in layer for j in range(size)) and test((i,*r))}
    assert cnt==cert['possible0']['columns'] and sum(w)>28*maximum
    cover=cert['possible0']['cover']
    assert len(cover)==29 and sorted(sum(cover,[]))==list(range(83)) and all(test(r) and len(r)<=5 for r in cover)
    return [cnt,maximum,sum(w)]

def catalog():
    # Build weights on the packed independent catalog in another order.
    data=np.fromfile(BULK/'ranks2',dtype='<u8')
    flags=(data>>54).astype(np.int16)
    allrows=data%(1<<54)
    assert np.array_equal(allrows,np.fromfile(BULK/'arm1',dtype='<u8'))
    assert np.array_equal(allrows[flags==0],np.fromfile(BULK/'arm0',dtype='<u8'))
    bins=[allrows[flags==m] for m in range(512)]
    return bins

def dual(bins,cert,allowed=0,mode=None):
    weights=np.array([0,*cert['weights']],dtype=np.int64)
    high=-10**18
    visited=0
    for m,codes in enumerate(bins):
        if not len(codes) or m&allowed:continue
        y=np.zeros(len(codes),dtype=np.int64)
        for k in (28,21,14,7,0):
            y+=weights[(codes>>k)&127]
        amount={'pools':int(m!=0),'cells':m.bit_count(),None:0}[mode]
        high=max(high,int(y.max())-amount*1000000)
        visited+=len(codes)
    total=sum(cert['weights'])
    if mode:
        assert high==cert['maximum'] and total-27*high==cert['numerator']
    return [visited,total,high]

def audit_subsets(b,bins):
    a=load('packed')['records']
    yes=set()
    no=set()
    for key,r in a.items():
        s=int(key)
        if r['status']=='YES':
            assert len(r['cover'])==27
            cuts=native_cuts(b,r['cover'])
            assert all(c and (not (s>>j&1) or 0 in c) for row in cuts for j,c in enumerate(row))
            allowed=sum(1<<j for j in range(9) if all(0 in row[j] for row in cuts))
            assert allowed==r['allowed']
            yes.update(i for i in range(512) if i&allowed==i)
        if r['status']=='NO':
            seen,total,cap=dual(bins,r,s)
            assert total>27*cap and seen==r['rows']
            no.update(i for i in range(512) if i&s==s)
    assert yes.isdisjoint(no)
    return dict(yes=Counter(i.bit_count() for i in yes),no=Counter(i.bit_count() for i in no),
                unknown=sorted(set(range(512))-yes-no),
                maximal=sorted(i for i in yes if all(i&j!=i or i==j for j in yes)),
                minimal=sorted(i for i in no if all(i&j!=j or i==j for j in no)))

if __name__=='__main__':
    t=time.monotonic()
    b=check_inputs()
    bins=catalog()
    if 'subset' in sys.argv:
        d=audit_subsets(b,bins)
        print(d)
        save('subset_audit',dict(**d,seconds=time.monotonic()-t))
    else:
        d=dict(counts=counts_check(b),zero=dual(bins,load('bound_zero'),511),
               pools=dual(bins,load('bound_pools'),mode='pools'))
        assert d['zero'][1]>40*d['zero'][2]
        assert d['pools'][1]-27*d['pools'][2]>3000000
        if (OUT/'bound_cells.json').exists():
            d['cells']=dual(bins,load('bound_cells'),mode='cells')
        print(d)
        save('audit',dict(**d,seconds=time.monotonic()-t))
