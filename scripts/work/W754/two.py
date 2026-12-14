"""Follow-up 4. Every unordered pair of effective positive lags."""
from inputs import *

def controls(source):
    rng=random.Random(754)
    records=[]
    for a,t,off in source:
        for d,e in [(1,2),(1,79),(2,3),(4,80),(80,80),(38,42),(78,79)]+[
            sorted(rng.sample(range(1,81),2)) for _ in range(24)]:
            x=rng.sample(range(82),a)
            h,j=[rng.choices([0,2,41,79,80,81],k=a+1) for _ in range(2)]
            def plant(w):
                return bytes((x[c]+h[w[i-d] if i>=d else -1]+j[w[i-e] if i>=e else -1])%82 for i,c in enumerate(w))
            i,k=rng.sample(off,2)
            u,v=t[i:i+80],t[k:k+80]
            z,r=plant(u),plant(v)
            records.append(line([a,d,e,1,1,*u,*v,*z,*r]))
            for shift in (2,41):
                changed=[(c+shift)%82 for c in z]
                records.append(line([a,d,e,int(shift%2==0),int(shift%41==0),*u,*u,*z,*changed]))
    buf=line([len(records)])+''.join(records)
    log,rc=run_native([G/'two','C'],buf)
    print(log)
    assert rc==0
    return dict(input_sha256=sha(buf.encode()),log=log)

def run():
    src=books()
    ctrl=controls(src.values())
    tr={tag+':'+p:row for tag,q in targets().items() for p,row in zip(('E1','E4'),q)}
    data=line([len(tr)])+''.join(line(v) for v in tr.values())
    data+=''.join(lang+' '+bookbuf(src[lang]) for lang in ['FI','EN'])
    reports=[]
    for mode in 'AB':
        path=G/('two'+mode+'.bin')
        t=time.perf_counter()
        log,rc=run_native([G/'two',mode,path],data)
        dur=time.perf_counter()-t
        print(mode,log,flush=True)
        assert not rc
        results={}
        ends={}
        times={}
        for ln in log.splitlines():
            key,taps,*values=ln.split()
            if key=='end':
                ends[taps]=list(map(int,values[:-1]))
                times[taps]=float(values[-1])
                assert ends[taps][2]==0
            else:
                r=list(map(int,values))
                assert r[0]==len(tr)*len(src[key][2])*[1,79,3081][int(taps)]
                assert r==sorted(r,reverse=True)
                results[key+taps]=r
        raw=path.read_bytes()
        reports.append((results,ends,raw,dict(times=times,wall_s=dur,size=len(raw),sha256=sha(raw))))
    assert reports[0][:3]==reports[1][:3] and len(ends)==2 and len(results)==6
    save('two',dict(input_sha256=sha(data.encode()),traces=list(tr),controls=ctrl,runs=[r[-1] for r in reports],
                    outcomes=['total','tested','mod2','mod82'],counts=results,joins=ends))
if __name__=='__main__':run()
