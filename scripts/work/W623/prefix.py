"""Cross-key nearest prefix certificate."""
from distance import *


def main():
    start=time.process_time()
    index=[]
    rows=bytearray()
    for name,r in bands(sources()[0]):
        for n,s in r.items():
            for i in range(len(s)-97):
                index.append((name,n,i))
                rows.extend(s[i+1:i+98])
    data=pack('i',len(index))+rows
    passes=[]
    previous=None
    for stride in (0,1):
        charts=bytearray()
        if stride:
            for a,b in KEYS:
                for t in range(1,25):
                    grid=audit.chart(a,b,t%41)
                    charts.extend(grid.index(c) for c in range(29))
        raw=subprocess.check_output([BULK/'distance','17',str(stride)],input=charts+data)
        lines=raw.decode().splitlines()
        print(stride,lines[-1],flush=True)
        assert not lines[-1].startswith('CAP')
        hits=sorted(tuple(map(int,l.split()[1:])) for l in lines if l.startswith('H'))
        assert len(hits)==int(lines[-1].split()[3])
        if previous is not None:assert previous==hits
        previous=hits
        passes.append([l for l in lines if l.startswith('D')])
    best=read(OUT/'windows.json')['bands']['FI21']['examples'][0]
    p,q,n,i=best
    j=index.index(('FI21',n,i))
    x=rows[97*j:97*j+24]
    ds=[t for t,(a,b) in enumerate(zip(running.mix(x,KEYS[p]),running.mix(x,KEYS[q]))) if a!=b]
    assert ds[0]==16 and len(ds)>=3
    hits.append((p,q,j,j,*ds[:3]))
    results=[]
    for same in (False,True):
        for d in range(3):
            optimum=max(r[4+d] for r in hits if not same or r[2]==r[3])
            r=next(r for r in hits if (not same or r[2]==r[3]) and r[4+d]==optimum)
            p,q,j,k=r[:4]
            x=rows[97*j:97*j+24]
            y=rows[97*k:97*k+24]
            a,b=running.mix(x,KEYS[p]),running.mix(y,KEYS[q])
            assert a==audit.scan(x,*KEYS[p],False) and b==audit.scan(y,*KEYS[q],False)
            assert [t for t in range(24) if a[t]!=b[t]][:3]==list(r[4:])
            results.append([same,d,optimum,p,q,index[j],index[k],list(r[4:])])
    print(results,flush=True)
    write(OUT/'prefix.json',dict(cpu=time.process_time()-start,passes=passes,results=results,
                                  commit=digest(dumps(hits[:-1]))))


if __name__=='__main__':main()
