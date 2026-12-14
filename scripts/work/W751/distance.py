"""When can a singular matrix help? Certify minimum rank-losing deletions."""
from feedback import *


def weight_a(y):
    # First nonzero coefficient always +1. Append all later tuples as a
    # ternary cube, including the empty suffix.
    hist=np.zeros(y.shape[1]+1,np.int64)
    for i in range(len(y)):
        u=np.arange(3**(len(y)-1-i))
        coeff=((u[:,None]//(3**np.arange(len(y)-1-i)))%3).astype(np.int16)
        x=(y[i]+coeff @ y[i+1:])%3
        hist+=np.bincount(np.count_nonzero(x,axis=1),minlength=len(hist))
    return hist


def weight_b(y):
    # All coefficients by splitting in half. Weight counts disagreements
    # of the two evaluations, i.e. negating the second set of coefficients.
    def enumerate_rows(rows):
        out=[bytes(y.shape[1])]
        for z in reversed(rows.tolist()):
            out+=[bytes((a+c*b)%3 for a,b in zip(w,z)) for c in (1,2) for w in out]
        return np.frombuffer(b''.join(out),np.uint8).reshape(len(out),-1)
    first,second=np.split(y,[len(y)//2])
    a,b=enumerate_rows(first),enumerate_rows(second)
    weights=np.count_nonzero(a[:,None,:]!=b[None,:,:],axis=2)
    hist=np.bincount(weights.ravel(),minlength=y.shape[1]+1)
    hist[0]-=1
    assert np.all(hist%2==0)
    return hist//2


def run(route):
    cpu=time.process_time()
    packets=eye_a() if route=='a' else eye_b()
    diff=difference if route=='a' else diff_b
    def rank(m):
        return len(reduce_a(m)[1]) if route=='a' else len(row_b(m))//m.shape[1]
    result=[]
    for p0 in packets:
        c=observed(p0,32)
        good=[j for j in range(30) if not np.any(c[:,3*j:3*j+3]==81)]
        y=diff(c,0)[:,good]
        hist=(weight_a if route=='a' else weight_b)(y)
        assert hist.sum()==(3**12-1)//2
        minimum=int(np.flatnonzero(hist)[0])
        # Exhibit a minimum support and independently test its complement.
        support=None
        for offset in range(1,3**12,2048):
            idx=np.arange(offset,min(offset+2048,3**12))
            a=(idx[:,None]//(3**np.arange(12))%3)
            z=(a @ y)%3
            where=np.flatnonzero(np.count_nonzero(z,axis=1)==minimum)
            if len(where):
                support=z[where[0]]!=0
                break
        assert support is not None and rank(y[:,~support])<12
        if minimum:
            assert rank(y[:,~support | (np.arange(len(good))==np.flatnonzero(support)[0])])==12
        score=[]
        cache={}
        for v in range(81):
            mat=diff(c,v)
            key=mat.tobytes()
            if key not in cache:
                ranks=[rank(mat[:,:n]) for n in (20,30)]
                for spec in MENU:
                    a=nuisance(route,mat,c,*spec,False)
                    if route=='a':
                        ranks.append(rank((mat.astype(int) @ kernel(a).T)%3))
                    else:
                        ranks.append(rank(np.vstack((mat,a)))-rank(a))
                cache[key]=ranks
            score.append(cache[key])
        result.append(dict(n=len(good),weights=hist.tolist(),minimum=minimum,
                      counts=[dict(Counter(col)) for col in zip(*score)],
                      digest=hashlib.sha256(repr(score).encode()).hexdigest()))
        print(route,len(result),minimum,round(time.process_time()-cpu,3),flush=True)
        assert time.process_time()-cpu<1800
    save('distance_'+route,dict(rows=result,fields='counts in order 20,30, periods 1..16, lags 1..31',
                                 cpu=time.process_time()-cpu))
    return result


if __name__=='__main__':
    for tiny in (np.eye(3,dtype=np.uint8),np.zeros((4,5),np.uint8),
                 np.array([[1,0,2,2],[0,2,1,1],[1,1,0,0]],np.uint8)):
        assert np.array_equal(weight_a(tiny),weight_b(tiny))
    a=run('a')
    b=run('b')
    assert a==b
    for lo,hi in ((0,1),(1,2),(2,18),(18,49)):
        total=Counter()
        for row in a:
            for c in row['counts'][lo:hi]:
                total.update(c)
        print(lo,hi,total)
