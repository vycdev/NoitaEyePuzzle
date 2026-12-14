"""Follow-up 1. An error covering design on the nonspare block positions."""
from primary import *


@lru_cache(None)
def design(n):
    assert 27<=n<=30
    universe=set(range(n))
    family={}
    def pad(indices):
        if len(indices)>=14:
            extra=sorted(universe-indices)[:5] if len(indices)==14 else [-1]
            family[tuple(sorted(indices))]=extra
        else:
            assert len(indices)==13
            for j in sorted(universe-indices)[:5]:
                pad(indices|{j})
    for a in range(1,32):
        pad({i for i in range(n) if (a & (32-n+i)).bit_count()%2})
    # Explicit, independent check on the FINAL sets of size 15 or more.
    masks=[sum(1<<j for j in set(idx)|({x} if x!=-1 else set()))
           for idx,ext in family.items() for x in ext]
    assert all(m.bit_count()>=15 for m in masks)
    for omit in itertools.combinations(range(n),4):
        errs=sum(1<<j for j in omit)
        assert any(not(errs&m) for m in masks)
    return list(family.items())


@lru_cache(None)
def native():
    f=ct.CDLL(str((TMP/'packed.dylib').resolve())).scan
    f.argtypes=[ct.c_void_p,ct.c_int]*3
    f.restype=ct.c_int
    return f


def candidates(route,t,rel):
    assert t.flags.c_contiguous and t.dtype==np.uint8
    test=np.ascontiguousarray(rel[:2],dtype=np.uint8)
    if route=='a':
        out=np.empty((CAP,2),np.int32)
        count=native()(t.ctypes.data,len(t)//3,test.ctypes.data,test.shape[1],out.ctypes.data,CAP)
        if count<0:
            raise OverflowError(('packed index',count))
        return out[:count].copy()
    ix=np.arange(len(t)//3-4*test.shape[1]+1,dtype=np.int32)
    return hash_index(t,ix,test,CAP)


def cols(matrix,kept):
    return matrix[:,list(kept)]


def plans(route,y,good):
    data=[]
    for base,extension in design(len(good)):
        selected=tuple(good[i] for i in base)
        tests=cols(y,selected)
        rel=kernel(tests) if route=='a' else dependencies(tests)
        assert len(rel)>=2 and not np.any((rel.astype(int) @ tests.T)%3)
        assert len(reduce_a(rel)[1])==len(rel)
        wide=np.zeros((len(rel),y.shape[1]),np.uint8)
        wide[:,selected]=rel
        extra=[-1 if x==-1 else good[x] for x in extension]
        data.append((selected,extra,wide))
    return data


def decisions(route,t,y,good,plan):
    base,extension,wide=plan
    raw=candidates(route,t,wide)
    # Omit the diagonal implicitly: every base has at least one nonzero Y.
    # An equal text block is impossible at ANY nonzero Y column.
    assert np.any(cols(y,base))
    pair=raw
    windows=np.lib.stride_tricks.sliding_window_view(t,12)
    for j in base if route=='a' else reversed(base):
        if len(pair)==0:
            break
        if not np.any(y[:,j]):
            continue
        if route=='a':
            u,v=windows[3*pair.T+12*j]
            pair=pair[np.any(u!=v,axis=1)]
        else:
            a,b=3*pair.T+12*j
            ok=np.zeros(len(pair),bool)
            for k in range(12):
                ok |= t[a+k]!=t[b+k]
            pair=pair[ok]
    checks=[tuple(base)+(x,) if x!=-1 else tuple(base) for x in extension]
    if route=='a':
        ker=[kernel(cols(y,z)) for z in checks]
    joined=[[] for _ in checks]
    blocks=np.lib.stride_tricks.sliding_window_view(t,12*y.shape[1])
    rank_pass=0
    for i,j in pair:
        i,j=int(i),int(j)
        if route=='a':
            d=((blocks[3*i]+3-blocks[3*j])%3).reshape(-1,12).T
            if flag_a(d,wide)==0:
                continue
            # wide tests dependencies on base only: compare rank on the base.
            if len(reduce_a(cols(d,base))[1])!=len(base)-len(wide):
                continue
        else:
            d=((blocks[3*j].astype(int)-blocks[3*i])%3).reshape(-1,12).T
            if row_b(cols(d,base))!=row_b(cols(y,base)):
                continue
        rank_pass+=1
        for h,z in enumerate(checks):
            if route=='a':
                ok=flag_a(cols(d,z),ker[h])==2
            else:
                ok=row_b(cols(d,z))==row_b(cols(y,z))
            if ok:
                joined[h].append((i,j))
    return len(raw),len(pair),rank_pass,[sorted(x) for x in joined]


def validate(source,route):
    from controls import matrix
    rng=random.Random(751)
    queries=0
    planted=0
    samples=0
    for lang,book in enumerate(source):
        for n in range(27,31):
            good=sorted(rng.sample(range(30),n))
            x=encode(book,keywords(lang,route)[n%8],route)
            offsets=rng.sample(range(len(book)-120),2)
            a,b=[x[3*i:3*i+360] for i in offsets]
            t=np.concatenate((a,b,a))
            y=(matrix(rng,12) @ (a.astype(int)-b).reshape(-1,12).T)%3
            faults=rng.sample(good,4)
            y[0,faults]=(y[0,faults]+1)%3
            seen=False
            for plan in plans(route,y,good):
                base,ext,wide=plan
                r=decisions(route,t,y,good,plan)
                queries+=1
                hits=[(0,120),(120,240)]
                for k,e in enumerate(ext):
                    if not set(faults)&(set(base)|{e}):
                        assert set(hits)<=set(r[3][k])
                        seen=True
                # Check all collisions against an explicit mathematical signature.
                if queries%11==1:
                    window=np.lib.stride_tricks.sliding_window_view(t,360)[::3].reshape(-1,30,12)
                    sig=(wide[:2].astype(int) @ window)%3
                    exact={(i,j) for i,u in enumerate(sig) for j in range(i+1,len(sig))
                           if u.tobytes()==sig[j].tobytes()}
                    found={tuple(x) for x in candidates(route,t,wide)}
                    assert exact<=found and (route=='a' or exact==found)
                    for k,e in enumerate(ext):
                        z=tuple(base) if e==-1 else (*base,e)
                        oracle=[]
                        for i,j in exact:
                            d=((window[i].astype(int)-window[j])%3).T
                            if row_b(cols(d,z))==row_b(cols(y,z)):
                                oracle.append((i,j))
                        assert sorted(oracle)==r[3][k]
                    samples+=1
            assert seen
            planted+=1
    return dict(plants=planted,queries=queries,oracle=samples)


def tasks(route):
    packets=eye_a() if route=='a' else eye_b()
    for packet in packets:
        c=observed(packet)
        if route=='a':
            y=difference(c,0)
            good=[j for j in range(30) if not (c[:,3*j:3*j+3]==81).any()]
        else:
            y=diff_b(c,80)
            good=sorted(set(range(30))-{j//3 for row in c.tolist() for j,v in enumerate(row) if v==81})
        yield y,good,plans(route,y,good)


def sweep_cover(route,mode):
    start,wall=time.process_time(),time.monotonic()
    books=p.books() if route=='a' else books_b()
    if mode=='controls':
        checks=validate(books,route)
        checks['cpu']=time.process_time()-start
        save('design_'+route,checks)
        print(checks)
        return
    work=list(tasks(route))
    rows=[]
    for lang,book in enumerate(books):
        for spaced in (1,0):
            text=book if spaced else book.replace(' ','')
            for k,alpha in enumerate(keywords(lang,route)):
                t=encode(text,alpha,route)
                for m,(y,good,sets) in enumerate(work):
                    st=time.process_time()
                    summary=[0,0,0,0,0]
                    largest=0
                    hits=[]
                    for h,plan in enumerate(sets):
                        if time.process_time()-start>1799:
                            raise TimeoutError('cover')
                        a,b,c,z=decisions(route,t,y,good,plan)
                        summary=[v+w for v,w in zip(summary,[a,b,c,len(z),sum(map(len,z))])]
                        largest=max(a,largest)
                        if any(z):
                            hits.append([h,z])
                    rows.append([lang,spaced,k,m,len(text)-119,len(good),len(sets),*summary,largest,hits])
                    if mode=='pilot':
                        print(m,summary,largest,round(time.process_time()-st,3),flush=True)
                if mode=='pilot':
                    print('pilot cost',time.process_time()-start)
                    return
                print(route,lang,spaced,k,round(time.process_time()-start,3),flush=True)
    save('cover_'+route,dict(rows=rows,fields='lang spaced key mechanical starts good bases raw filtered matched_bases final_sets subset_matches max_raw hits',
        cpu=time.process_time()-start,wall=time.monotonic()-wall))


if __name__=='__main__':
    sweep_cover(*sys.argv[1:])
