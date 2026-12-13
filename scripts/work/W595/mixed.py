from bounds import *

def strict_idx():
    strict=np.fromfile(BULK/'ranks1',dtype='<u8')%2**54
    codes=np.fromfile(BULK/'arm1',dtype='<u8')
    # The rank traversal has lexicographic order, so left-align nonzero bytes.
    def key(c):
        k=c.copy()
        for i in range(4):k[k<128**4]<<=7
        return k
    keyed=key(codes)
    assert np.all(keyed[1:]>keyed[:-1])
    ids=np.searchsorted(keyed,key(strict))
    assert np.array_equal(codes[ids],strict)
    return ids

def runmixed(name,rows,ids):
    start=time.monotonic()
    size=np.count_nonzero(rows,axis=1)
    cost={'groups':np.ones(len(rows),dtype=np.int64),'population':size,
          'lex':30+size}[name]
    cost[ids]=0
    active=rows[:,1]==0
    active[ids]=True
    # Sparse seed with at least one feasible 27-cover.
    for row in read_json(OUT/'arm1.json')['cover']:
        key=np.array(sorted([a+1 for a in row],reverse=True)+[0]*(5-len(row)))
        ix=np.flatnonzero(rows[:,0]==key[0])
        active[ix[np.all(rows[ix]==key,axis=1)]]=True
    bound,slack=price(rows,cost,True,active)
    print(name,bound,flush=True)
    save('price_'+name,bound)
    if name=='groups':return  # reduce.py decides the 3-group residual
    val,w=integer(rows,cost,True,active,bound['lower'],slack,595)
    pads2=verify(csv_bodies(),w,True)
    p1=[[pads(b,row,1,1) for b in csv_bodies()] for row in w]
    large=[row for row,ps in zip(w,p1) if not all(ps)]
    groups=len(large)
    pop=sum(map(len,large))
    assert val==dict(groups=groups,population=pop,lex=30*groups+pop)[name]
    save('mixed_'+name,dict(**bound,cover=w,groups=groups,exceptional=large,population=pop,
                            padded=pads2,strict=p1,seconds=time.monotonic()-start))
    print(name,groups,pop,time.monotonic()-start,flush=True)
if __name__=='__main__':
    rows,mask=table()
    ids=strict_idx()
    for name in sys.argv[1:]:runmixed(name,rows,ids)
