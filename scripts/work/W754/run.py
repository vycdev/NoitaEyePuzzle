"""W754 primary test, including controller/multiplicity and full mask controls."""
from inputs import *
from collections import Counter

def invoke(buf,stem):
    runs=[]
    for mode in 'AB':
        path=G/(stem+mode+'.bin')
        t=time.perf_counter()
        log,rc=run_native([G/'scan',mode,path],buf)
        elapsed=time.perf_counter()-t
        lines=log.splitlines()
        print(stem,mode,lines[-1],rc,flush=True)
        assert not rc, 'CPU cap, incomplete'
        data=path.read_bytes()
        rows=[r.split()[:-1] for r in lines]
        runs.append((rows,data,dict(wall_s=elapsed,cpu_s=float(lines[-1].split()[-1]),
                                     output_sha256=sha(data),size=len(data))))
    assert runs[0][:2]==runs[1][:2]
    return *runs[0][:2],[r[-1] for r in runs]

def controls(book):
    start=time.perf_counter()
    rng=random.Random(754)
    records=[]
    def add(a,d,l,r,u,v,expected):
        records.append(line([a,d,expected])+line(l)+line(r)+line(u)+line(v))
    # Every mask/lag/book. Include repeated words at the same offset.
    for tag,B,st,f,b in configs():
        bar=B[0] if st==1 else 5
        for d,(a,text,off) in itertools.product(range(1,5),book.values()):
            x=rng.sample(range(82),a)
            h=rng.choices([0,2,41,79,80,81],k=a+1)
            i,j=rng.sample(off,2)
            l,r=text[i:i+80],text[j:j+80]
            z=[]
            for w in [l,r]:
                plain=model(w,x,h,d)
                assert any(x[c]+h[w[t-d] if t>=d else -1]>=82 for t,c in enumerate(w))
                y=[int(row[c]) for row,c in zip(f,plain,strict=True)]
                head=[B[74]] if st==1 else [B[74],66,5]
                wire=prior.w21.enc_sd(B,y,st,head)
                assert wire==head+masks.sd_encode(B,y,bar)
                observed=masks.sd_trace(B,wire[st:],bar)
                assert bytes(masks.unmask(observed,b).tolist())==plain
                z.append(plain)
            add(a,d,l,r,*z,80)
            add(a,d,l,l,z[0],z[0],80)
            # Distinct repeated edges. Each side is still feasible in isolation
            # after altering *every* instance of the last right-hand edge.
            A,C=rng.sample(range(a-1),2)
            l=bytes([A]*d+[C]*(80-d))
            r=bytes([C]*d+[A]*(80-d))
            u=model(l,x,h,d)
            v=model(r,x,h,d)
            add(a,d,l,r,u,v,80)
            for delta in (2,41):
                v2=v[:2*d]+bytes((c+delta)%82 for c in v[2*d:])
                add(a,d,l,r,u,v2,2*d)
    # Force two nonsingleton components: A,B point to C,D and C,D point
    # to A,B. The reset vertex is attached to A only. No H injectivity.
    for a,_,_ in book.values():
        for d in range(1,5):
            w=bytes(j for j in [0,2,0,3,1,2,1,3]*10 for _ in range(d))[:80]
            u=model(w,list(range(78,82))+list(range(a-4)),[80]*(a+1),d)
            add(a,d,w,w,u,u,80)
    trial=str(len(records))+'\n'+''.join(records)
    log,rc=run_native([G/'scan','C'],trial)
    print(log)
    assert rc==0
    # Three exact occurrences of the same legal excerpt, one near copy.
    # Last letter on side two differs by two in z only, after both pass 64.
    w=bytes([0,1]*39+[0,2])
    u=model(w,[0,1,2,3,4],[0]*6,1)
    v=u[:-1]+bytes([4])
    b=(5,(w+bytes([4]))*3+w[:-1]+bytes([0]),[0,81,162,243])
    buf=bookbuf(b)*2
    for name,r in [('ok',u),('changed',v)]:
        buf+=line([name,0,1])+line(u)+line(r)
    rows,data,times=invoke(buf,'join_control')
    assert all(row[1:]==['4','4','4','16'] for row in rows)
    # When z agrees at the end, different endings force X equality.
    # When it differs, the same ending forces a cycle instead. Different
    # endings then leave a free choice for H(1) and the unused letters.
    grid=np.frombuffer(data,'u1').reshape(2,24,2)
    assert np.all(grid[:,:8]==[64,0])
    assert np.all(grid[:,8:,0]>=64)
    assert np.all(grid[0,8:,0].reshape(4,4)[:3,:3]==80)
    assert np.all(grid[1,8:,0].reshape(4,4)[:3,:3]==79)
    for i,j in itertools.product(range(4),repeat=2):
        same=(i==3)==(j==3)
        assert grid[0,8+4*i+j].tolist()==([80,0] if same else [79,2])
        assert grid[1,8+4*i+j].tolist()==([79,1] if same else [80,0])
    save('controls',dict(native=log,plants=len(records),input_sha256=sha(trial.encode()),
                         join_grid=grid[:,8:].tolist(),times=times,wall_s=time.perf_counter()-start))

def pack(codes):
    x=np.frombuffer(codes,'u1').reshape(-1,2)
    depth=x[:,0]
    return dict(n=len(x),max=int(depth.max(initial=0)),
                fail_counts=np.bincount(x[:,1],minlength=4).tolist(),
                depth=np.bincount(depth).tolist(),
                tiers=[int((depth>=t).sum()) for t in (40,64,80)])

def primary(book):
    traces=targets()
    source={}
    for tag,(a,text,off) in book.items():
        source[tag]=dict(a=a,n=len(text),offsets=len(off),distinct80=len({text[i:i+80] for i in off}),
                         normalized_sha256=sha(text),pairs=len(off)**2)
    jobs={}
    for i,lang in enumerate(book):
        for d,(name,(u,v)) in itertools.product(range(1,5),traces.items()):
            tag=f'{lang}_{name}_{d}'
            jobs[tag]=line([tag,i,d])+line(u)+line(v)
    buf=''.join(map(bookbuf,book.values()))+''.join(jobs.values())
    rows,data,times=invoke(buf,'primary')
    assert [r[0] for r in rows]==list(jobs)
    cur=0
    out={}
    for tag,*nums in rows:
        n,l,r,j=map(int,nums)
        assert j==min(2000000,l*r) and n==len(book[tag[:2]][2])
        info={}
        for label,k in zip(['E1','E4','join'],[n,n,j]):
            info[label]=pack(data[cur:cur+2*k])
            cur+=2*k
        assert info['E1']['tiers'][1]==l and info['E4']['tiers'][1]==r
        info['join_cap']=l*r>j
        out[tag]=info
    assert cur==len(data)
    save('primary',dict(source=source,files=prior.files(),input_sha256=sha(buf.encode()),runs=times,
        aliases=aliases(traces),traces={k:sha(u+v) for k,(u,v) in traces.items()},cells=out))
    for lang in book:
        print(lang,source[lang])
        for p in ['E1','E4','join']:
            cells=[r[p] for k,r in out.items() if k.startswith(lang)]
            print(p,max(c['max'] for c in cells),np.sum([c['tiers'] for c in cells],axis=0),
                  np.sum([c['fail_counts'] for c in cells],axis=0))

if __name__=='__main__':
    text=books()
    controls(text)
    if 'controls' not in sys.argv: primary(text)
