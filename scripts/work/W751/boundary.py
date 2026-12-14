"""Smallest globally empty tier for the original word starts."""
from primary import *


@lru_cache(None)
def ranklib():
    fn=ct.CDLL(str((TMP/'boundary.dylib').resolve())).ranks
    fn.argtypes=[ct.c_int,ct.c_void_p,ct.c_int,ct.c_int,ct.c_void_p,ct.c_int,ct.c_void_p]
    fn.restype=ct.c_int
    return fn


def ranked(t,pairs,n,route):
    if not len(pairs):
        return np.empty(0,np.uint8)
    pairs=np.ascontiguousarray(pairs,np.int32)
    assert t.flags.c_contiguous and t.dtype==np.uint8
    ans=np.empty(len(pairs),np.uint8)
    ret=ranklib()(int(route=='b'),t.ctypes.data,len(t)//3,n,pairs.ctypes.data,len(pairs),ans.ctypes.data)
    assert ret==0
    return ans


def admit(route,t,ix,rel):
    depth=min(2,len(rel))
    assert depth>0
    fn=sorted_index if route=='a' else hash_index
    pair=ix[fn(t,ix,rel[:depth],(CAP-len(ix))//2)]
    initial=len(ix)+2*len(pair)
    if len(rel)>depth:
        if route=='a':
            pair=suffix_test(t,pair,rel)
        else:
            keep=[]
            for i in range(0,len(pair),4096):
                part=pair[i:i+4096]
                valid=np.ones(len(part),bool)
                trits=np.lib.stride_tricks.sliding_window_view(t,12)
                for r in rel[depth:]:
                    acc=np.zeros((len(part),12),np.int16)
                    for j in np.flatnonzero(r):
                        x,y=trits[3*part.T+12*j]
                        acc+=(x.astype(np.int16)-y)*int(r[j])
                    valid&=~np.any(acc%3,axis=1)
                keep.append(part[valid])
            if keep:
                pair=np.concatenate(keep)
    n=rel.shape[1]
    expected=n-len(rel)
    ok=pair[ranked(t,pair,n,route)==expected]
    return initial,len(ix)+2*len(pair),2*len(ok)+len(ix)*int(expected==0),ok


def audit():
    rng=random.Random(751)
    tests=0
    for _ in range(30):
        t=np.array(rng.choices(range(3),k=12*20*8),np.uint8)
        t[480:720]=t[:240]
        ix=np.arange(8)*80
        if _%3==0:
            t[252:480]=t[12:240]
        y=((t[:240].astype(int)-t[240:480])%3).reshape(-1,12).T
        for n in (13,14,15,20):
            z=y[:,:n].copy()
            if _%2:
                z[0,n-1]=(z[0,n-1]+1)%3
            valid=0
            pairs=list(itertools.product(ix,repeat=2))
            ranks=[]
            for i,j in pairs:
                d=((t[3*i:3*i+12*n].astype(int)-t[3*j:3*j+12*n])%3).reshape(-1,12).T
                valid+=int(row_b(z)==row_b(d))
                ranks.append(len(reduce_a(d)[1]))
            for r,fn in [('a',kernel),('b',dependencies)]:
                assert np.array_equal(ranked(t,pairs,n,r),ranks)
                assert admit(r,t,ix,fn(z))[2]==valid
            tests+=len(pairs)
    print('finite',tests)
    return tests


def grid_for(route,n):
    packets=eye_a() if route=='a' else eye_b()
    ranks=Counter()
    groups={}
    for m,pkt in enumerate(packets):
        c=observed(pkt,n)
        for v in range(81):
            if route=='a':
                y=difference(c,v)
                rel=kernel(y)
            else:
                y=diff_b(c,v)
                rel=dependencies(y)
            ranks[n-len(rel)]+=1
            g=groups.setdefault(rel.tobytes(),(rel,[]))
            g[1].append((m,v))
    return list(groups.values()),dict(ranks)


def sweep(route):
    cpu,wall=time.process_time(),time.monotonic()
    checks=audit()
    books=p.books() if route=='a' else books_b()
    tiers=[]
    for n in range(13,21):
        cells,ranks=grid_for(route,n)
        summary=[]
        for lang,text in enumerate(books):
            ix=indices(text,route)
            for k,alpha in enumerate(keywords(lang,route)):
                t=encode(text,alpha,route)
                tab=np.zeros((12,81,2),np.int64)
                maximum=0
                for rel,mv in cells:
                    if time.process_time()-cpu>1799:
                        raise TimeoutError('prefix')
                    initial,full,passes,accepted=admit(route,t,ix,rel)
                    maximum=max(initial,maximum)
                    for a,b in mv:
                        tab[a,b]=[full,passes]
                digest=hashlib.sha256(tab.tobytes()).hexdigest()
                summary.append([lang,k,maximum,*tab.sum(axis=(0,1)).tolist(),
                                int(np.count_nonzero(tab[:,:,1])),digest])
            print(route,n,lang,time.process_time()-cpu,flush=True)
        tiers.append(dict(n=n,groups=len(cells),ranks=ranks,summary=summary))
        print(n,sum(x[4] for x in summary),flush=True)
        if all(x[4]==0 for x in summary):
            if n>=15:
                break
    save('boundary_'+route,dict(tiers=tiers,checks=checks,cpu=time.process_time()-cpu,
          wall=time.monotonic()-wall,fields='lang key max_candidates kernel_pass exact_pairs nonempty_cells count_digest'))


if __name__=='__main__':
    sweep(sys.argv[1])
