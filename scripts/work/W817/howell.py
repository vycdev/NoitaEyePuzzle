"""Full E4. Check each residue class collision in the original event equations."""
from crt import *

libh=C.CDLL(str(TMP/'howell.dylib'))
libh.span.argtypes=[i,i,i,p,p]
libh.span.restype=i
libh.close_panel.argtypes=[p,i,p,i,C.POINTER(i),C.POINTER(i),C.POINTER(z)]
libh.close_panel.restype=None


def tiny_mod():
    rand=rng('howell')
    totals=Counter()
    for m in range(2,13):
        for trial in range(40):
            d=rand.randrange(1,4)
            rows=[bytes(rand.choices(range(m),k=d)) for _ in range(rand.randrange(1,6))]
            points=[x for x in itertools.product(range(m),repeat=d)
                    if all(dot(x,r)%m==0 for r in rows)]
            for j in range(24):
                target=bytes(rand.choices(range(m),k=d))
                val=libh.span(m,d,len(rows),b''.join(rows),target)
                assert bool(val)==all(dot(x,target)%m==0 for x in points)
                totals[val]+=1
    return totals


def close(a,t,w,sample):
    n=len(w)
    kind=(i*84)(); k=(i*84)()
    proof=(z*(n*83*84))() if sample else None
    libh.close_panel(t,a,w,n,kind,k,proof)
    h=kind[0]
    counter=Counter()
    for m in range(h,84):
        if not kind[m]:
            return h,m,counter
        q=k[m]
        assert q>1 and m%q==0
        counter['pigeonhole' if q<m else 'collision']+=1
        if sample:
            second=set()
            first=set()
            for u in range(m//q):
                at=n*(83*m+u)
                v=proof[at:at+n]
                reader=Counter();glyph=Counter();step=Counter()
                for j,b in enumerate(v):
                    if b:
                        reader[t[j]]+=b;glyph[w[j]]-=b
                        for x in t[:j]:
                            step[x]+=b
                left,right=(glyph,reader) if kind[m]==1 else (reader,glyph)
                assert all(not x%q for x in list(right.values())+list(step.values()))
                lab=sorted((x%q,key) for key,x in left.items() if x%q)
                assert [z for z,_ in lab]==[1,q-1]
                first.add(lab[1][1]);second.add(lab[0][1])
            if q>2:
                assert len(first)==1 and len(second)==m//q and not first&second
            else:
                assert len(first|second)==1+m//q
    return h,0,counter


def controls():
    rand=rng('howell-controls')
    for a,(book,starts,_) in books().items():
        for j in range(24):
            b,s=[bytes(rand.sample(range(83),83)) for _ in range(2)]
            m=Rings(b,s)
            key=m.draw(rand,a)
            o=rand.choice(starts[:-60])
            t=book[o:o+118]
            w=physical(m,t,key)
            assert close(a,t,w,True)[1]>0


def main():
    start=time.process_time()
    tiny=tiny_mod()
    controls()
    rows,_=common.messages()
    invariance(rows)
    data={'plants':48,'tiny':tiny,'setup_cpu':time.process_time()-start,'cells':[]}
    print('plants',48,'tiny',tiny,flush=True)
    t=time.process_time()
    for a,(book,starts,_) in books().items():
        for f in (1,3):
            w=rows[6][f:]
            offsets=[k for k in starts if k+len(w)<=len(book)]
            first,_=screen(a,book,offsets,[w])
            rem=[k for k,y in zip(offsets,first) if y<=0]
            status=[]
            for j in range(0,len(rem),1024):
                assert time.process_time()-t<207
                status+=crt(a,book,rem[j:j+1024],[w])
            assert crt(a,book,rem[:64],[w],True)==status[:64]
            loose=[k for k,y in zip(rem,status) if y==0]
            print(a,f,len(w),'after CRT',len(loose),round(time.process_time()-t,2),flush=True)
            codes=Counter()
            sizes=Counter()
            checks=Counter()
            for j,k in enumerate(loose):
                assert time.process_time()-t<207
                h,miss,methods=close(a,book[k:k+len(w)],w,j<16)
                codes[miss]+=1
                sizes[h]+=1
                checks.update(methods)
            data['cells'].append(dict(a=a,frame=f,n=len(w),total=len(offsets),out=len(loose)-codes[0],
                                      prior=Counter(first),crt=Counter(status),first_miss=codes,
                                      component=sizes,methods=checks))
            data['cpu']=time.process_time()-t
            print(a,f,'first miss or 0',codes,checks,round(data['cpu'],2),flush=True)
            save('howell.json',data)


if __name__=='__main__':
    main()
