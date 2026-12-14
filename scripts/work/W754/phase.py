"""Follow-up 2. Compare two exhaustive phase traversals."""
from inputs import *
from collections import Counter

def stream(s,n,k):
    if k=='R':
        result=[]
        for _ in range(n):
            s,r=prior.w9.draw_round(s,82)
            result.append(r)
        return (np.arange(82)+np.array(result)[:,None])%82
    return masks.maps(s,n)[k][0]

def traverse(source,jobs,stem):
    buf=''.join(map(bookbuf,source))
    for tag,s,n,k,y in jobs:
        buf+=line([tag,s,n,k])+line(y[0])+line(y[1])
    times=[]
    files=[]
    for mode in 'AB':
        path=G/(stem+mode+'.bin')
        t=time.perf_counter()
        log,rc=run_native([G/'phase',mode,path],buf)
        elapsed=time.perf_counter()-t
        if rc:
            print(log[-500:]); raise RuntimeError("CPU cap")
        data=path.read_bytes()
        times.append(dict(wall_s=elapsed,cpu_s=float(log.splitlines()[-1].split()[-1]),
                          output_sha256=sha(data),size=len(data)))
        print(stem,mode,times[-1],flush=True)
        files.append(([ln.split()[:-1] if ln.startswith('end ') else ln.split() for ln in log.splitlines()],data))
    assert files[0]==files[1]
    raw,data=files[0]
    totals={}
    marks={}
    initial={}
    hashes={}
    pos=0
    kind=np.dtype([('index','i4'),('phase','i4'),('reason','u1')])
    for row in raw:
        tag,side,*rest=row
        if tag=='end':
            hashes[side]=int(rest[0])
            continue
        i,d,*counts=map(int,rest)
        key=f'{tag}:{side}:{i}:{d}'
        totals[key]=counts
        if side=='J':
            assert not counts[2]
            assert data[pos:pos+counts[0]].count(0)==counts[1]
            pos+=counts[0]
            continue
        length=sum(counts)
        ans=np.frombuffer(data,dtype=kind,count=length,offset=pos)
        pos+=9*length
        assert np.bincount(ans['reason'],minlength=4).tolist()==counts
        marks[key]=ans
        initial[key]=np.bincount(ans['reason'][ans['phase']==0],minlength=4).tolist()
    assert pos==len(data) and list(hashes)==[j[0] for j in jobs]
    return dict(times=times,input_sha256=sha(buf.encode()),results=totals,trace_hashes=hashes,skip0=initial),marks

def controls():
    rng=random.Random(754)
    src=[]
    for a,text,off in books().values():
        src.append((a,text,rng.sample(off,7)))
    jobs=[];pl=[]
    for i,k in enumerate('WIR'):
        s=STOPS[1][1]
        for j,phase in enumerate([0,1,65535,65536]):
            l=(i+j)%2
            d=j+1
            a,text,starts=src[l]
            x=rng.sample(range(82),a)
            h=rng.choices([0,2,41,80],k=a+1)
            f=stream(s*pow(16807,phase,P)%P,L,k)
            tag=f'{k}{phase}'
            y=[]
            for pos in starts[:2]:
                z=list(model(text[pos:pos+80],x,h,d))
                y.append(f[np.arange(80),z].tolist())
            jobs.append((tag,s,phase+1,k,y))
            pl.append((tag,phase,l,d))
    record,marks=traverse(src,jobs,'phase_control')
    for tag,phase,i,d in pl:
        for p in range(2):
            assert (p,phase,0) in marks[f'{tag}:{p}:{i}:{d}'].tolist()
        assert record['results'][f'{tag}:J:{i}:{d}'][1]>=1
    # Short complete oracle: compute the direct unmasking at every phase,
    # then all simultaneous parallel-edge tests on both books and sides.
    direct=0
    for tag,s,n,k,y in jobs:
        if n>2:continue
        for phase in range(n):
            f=stream(s*pow(16807,phase,P)%P,L,k)
            for p in range(2):
                z=[list(row).index(v) for row,v in zip(f,y[p],strict=True)]
                for i,(a,text,off) in enumerate(src):
                    for d in range(1,5):
                        expected=[]
                        for j,t in enumerate(off):
                            w=text[t:t+80]
                            edges=list(zip(w,bytes([a]*d)+w[:-d]))
                            if len(set(edges))==len(set(zip(edges,z))):expected.append(j)
                            direct+=1
                        ans=marks[f'{tag}:{p}:{i}:{d}']
                        assert ans['index'][ans['phase']==phase].tolist()==expected
    return dict(plants=pl,oracle=direct,runs=record['times'],sha256=record['input_sha256'])

def main():
    ctrl=controls()
    tr=targets()
    source=list(books().values())
    jobs=[]
    wire=prior.eyes()
    for deck,s,n in [('D9',1465118639,65536),('D',278659395,65537)]:
        for st,k in itertools.product((1,3),'WIR'):
            tag=f'{deck}_c{st}_{k}'
            pair=[wire[f'{deck}-SD-c{st}'][p][:80] for p in (0,6)]
            jobs.append((tag,s,n,k,pair))
    res,marks=traverse(source,jobs,'phase')
    matched=0
    named=np.zeros(4,dtype=np.int64)
    bylag=np.zeros((4,4),dtype=np.int64)
    # Verify both start states for the full deck and the D9 start.
    for i,d in itertools.product(range(2),range(1,5)):
        a,t,off=source[i]
        w=np.lib.stride_tricks.sliding_window_view(np.frombuffer(t,'u1'),80)[off].astype('i4')
        edge=w+32*np.column_stack((np.full((len(w),d),a,dtype='i4'),w[:,:-d]))
        # Group equal (h,x), then compare the z values at adjacent times
        # in each group. No mixed integer encoding of (h,x,z) is needed.
        order=np.argsort(edge,axis=1)
        same=np.diff(np.take_along_axis(edge,order,axis=1),axis=1)==0
        row,col=np.where(same)
        left=order[row,col]
        right=order[row,col+1]
        for tag,s,n,k,y in jobs:
            for side in (0,1):
                ans=marks[f'{tag}:{side}:{i}:{d}']
                bylag[d-1]+=np.bincount(ans['reason'],minlength=4)
                named+=np.bincount(ans['reason'],minlength=4)
                if n==65537:
                    mid=(ans['phase']>0)&(ans['phase']<65536)
                    named+=np.bincount(ans['reason'][mid],minlength=4)
                for ph in range(n-65535):
                    zi=np.array(list(tr[tag if ph==0 else 'D1'+tag[1:]][side]))
                    idx=np.where(np.bincount(row[zi[left]!=zi[right]],minlength=len(w))==0)[0]
                    check=ans[ans['phase']==ph]
                    assert idx.tolist()==check['index'].tolist() and not np.any(check['reason']==0)
                    matched+=len(off)
    # Primary 64 failure is necessary under extension. Also check the
    # independently recorded primary count on each of the 288 sides.
    p=json.loads((OUT/'primary.json').read_bytes())
    assert all(v[side]['tiers'][1]==0 for v in p['cells'].values() for side in ('E1','E4'))
    assert matched==sum(v[side]['n'] for v in p['cells'].values() for side in ('E1','E4'))
    res.update(controls=ctrl,skip0_decisions=matched,named=named.tolist(),bylag=bylag.tolist())
    print('bylag',bylag,'named',named,'joint',np.sum([r for t,r in res['results'].items() if ':J:' in t],axis=0))
    save('phase',res)
if __name__=='__main__':main()
