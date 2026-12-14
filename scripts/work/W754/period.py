"""Follow-up 9. A periodic key with an unrestricted advance each period."""
from inputs import *
from rows import extended

def controls(src):
    rng=random.Random(754)
    jobs=[]
    for a,text,off in src.values():
        for q in range(1,33):
            d=(q-1)%4+1
            x=rng.sample(range(82),a)
            h=rng.choices([0,5,81],k=a+1)
            key=rng.choices(range(82),k=q)
            inc=(0,2,41,81)[d-1]
            i,j=rng.sample(off,2)
            u,v=text[i:i+80],text[j:j+80]
            def plant(w):
                return bytes((z+key[t%q]+inc*(t//q))%82 for t,z in enumerate(model(w,x,h,d)))
            z,r=plant(u),plant(v)
            # Each smaller period is also legal at a maximal multiple.
            big=q*(32//q)
            assert 17<=big<=32
            assert all((key[t%q]+inc*(t//q))%82==(key[(t%big)%q]+inc*((t%big)//q)+
                        (big//q)*inc*(t//big))%82 for t in range(80))
            for k in sorted({q,big}):
                jobs.append(line([a,d,k,1,1,*u,*v,*z,*r]))
                for shift in (41,2):
                    wrong=[(t+shift)%82 for t in z]
                    jobs.append(line([a,d,k,int(shift%2==0),int(shift%41==0),*u,*u,*z,*wrong]))
    buf=line([len(jobs)])+''.join(jobs)
    raw,rc=run_native([G/'period','C'],buf)
    assert rc==0
    print(raw)
    return dict(log=raw,sha256=sha(buf.encode()))

def main():
    src=books()
    ctrl=controls(src)
    tr={k:v for k,v in extended().items() if k.split('_')[-1] in ('U','W','I','R')}
    assert len(tr)==22
    buf=''.join(line(s) for p in tr.values() for s in p)+''.join(k+' '+bookbuf(src[k]) for k in ('FI','EN'))
    runs=[]
    for mode in 'AB':
        path=G/('period'+mode+'.bin')
        t=time.perf_counter()
        log,rc=run_native([G/'period',mode,path],buf)
        elapsed=time.perf_counter()-t
        print(mode,log.splitlines()[-1],rc)
        assert not rc
        times=[]
        cells={}
        for ln in log.splitlines():
            if ln.startswith('end '):
                times.append(float(ln.split()[-1]))
                continue
            lang,d,q,j,*vals=ln.split()
            cells[f'{lang}:{d}:{q}:{list(tr)[int(j)]}']=list(map(int,vals))
        assert len(cells)==2816
        raw=path.read_bytes()
        runs.append((cells,raw,dict(times=times,wall_s=elapsed,size=len(raw),sha256=sha(raw))))
    assert runs[0][:2]==runs[1][:2]
    print('caps',sum(r[2]*r[3]>r[4] for r in cells.values()))
    for lang in src:
        grid=np.array([v for k,v in cells.items() if k.startswith(lang)])
        print(lang,grid.sum(axis=0),grid.max(axis=0))
    save('period',dict(cells=cells,input_sha256=sha(buf.encode()),controls=ctrl,runs=[r[2] for r in runs],
        fields=['E1_mod2','E4_mod2','E1_mod82','E4_mod82','pairs','joint_mod2','joint_mod82']))
if __name__=='__main__':main()
