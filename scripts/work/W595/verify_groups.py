from groups import *
from verify import check_padding

@lru_cache(None)
def literal_flags(a,b):
    # Enumerate eight starting stocks. Cross-check using padded blocks
    # rather than the pair graph used to discover incompatible cliques.
    return admissible((a,b),2)

def test_positive(rec):
    cover=rec['cover']
    groups=rec['groups']
    assert len(cover)==27 and sorted(sum(cover,[]))==list(range(83))
    for row,prefixes in zip(cover,rec['prefixes']):
        for m,prefix in zip(groups,prefixes):
            assert len(prefix)<2*len(row)
            for i,w in enumerate(bodies):
                if m>>i&1:
                    stock=Counter(row*2)
                    for x in prefix+list(w):
                        if x not in row:continue
                        if not sum(stock.values()):stock=Counter(row*2)
                        stock[x]-=1
                        assert stock[x]>=0

def check():
    t=time.monotonic()
    data=load('bipart')['records']
    expected={p for p in partitions(511) if len(p)==2}
    assert len(data)==255
    counter=Counter()
    passing=[]
    for item in data.values():
        ps=tuple(item['groups'])
        expected.remove(ps)
        mode=item['status']
        if mode=='CLIQUE':
            group=sorted(item['clique'])
            assert len(set(group))>27
            for a,b in combinations(group,2):
                allowed=literal_flags(a,b)
                assert any(not (allowed>>s&1) for s in ps)
        elif mode=='YES':
            test_positive(item)
            passing.append(ps)
        elif mode=='NO':
            codes=make(ps,alt=True)
            assert len(codes)==item['columns']
            assert hashlib.sha256(codes).hexdigest()==item['digest']
            w=np.array([0,*item['weights']],dtype=np.int64)
            mx=max(sum(w[(codes>>shift)&127] for shift in range(0,35,7)))
            assert int(w.sum())>27*int(mx)
        else:
            raise RuntimeError((ps,mode))
        counter[mode]+=1
        if sum(counter.values())%10==0:print(counter,flush=True)
    assert not expected
    print(counter,passing)
    save('bipart_audit',dict(totals=counter,passing=passing,seconds=time.monotonic()-t))

if __name__=='__main__':check()
