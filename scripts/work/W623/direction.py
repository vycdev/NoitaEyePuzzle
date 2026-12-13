from windows import *
from collections import Counter
from itertools import combinations


def pair_types(n):
    counts=Counter()
    for (a,b),(c,d) in combinations(KEYS,2):
        if a==c:mode=0
        elif 2*(a-c)==d-b:mode=2
        elif 3*(a-c)==d-b:mode=3
        else:continue
        seen={66}
        possible={66}
        for t in range(1,136):
            labels=set()
            for x in range(n):
                q,r=divmod(x,2)
                if mode and 2+r!=mode:continue
                v=int(mode!=0)
                w=(q+t+(r+2)*a+v*b)%41
                assert w==(q+t+(r+2)*c+v*d)%41
                if all((t+bb*((w-aa-bb*v)%41))%41%2==r^v for aa,bb in [(a,b),(c,d)]):
                    labels.add((2*w+v+17*t)%82)
            if not labels:break
            possible={z+(z>=y) for y in possible for z in labels}
            seen.update(possible)
        else:
            counts[str(mode)+'_'+('full' if len(seen)==83 else 'missing')]+=1
    old=next(r for r in read(OUT/'support.json')['results'] if r['same'] and r['n']==n)
    assert sum(counts.values())==sum(old['stats'].values())
    assert sum(v for k,v in counts.items() if k.endswith('full'))==old['stats']['initial']
    return dict(counts)


def run():
    start=time.process_time()
    rows=[(name,n,s) for name,r in bands(sources()[0]) for n,s in r.items()]
    raw=b''.join(bytes(c+65 for c in s)+b'\n' for _,_,s in rows)
    out=subprocess.check_output([BULK/'direction'],input=raw).decode().splitlines()
    report=[]
    for (name,n,s),line in zip(rows,out[:-1]):
        t,p,i,mode,*hist=map(int,line.split())
        assert sum(hist)==64*(len(s)-97)
        x=s[i+1:i+1+min(len(s)-i-1,135)]
        z=audit.scan(x,*KEYS[p],False)
        types=[2+(u%2) if v%2 else 0 for u,v in zip(x,z)]
        assert all(m==mode for m in types[:t]) and types[t]!=mode
        equations=[(u%2+2,v%2,(v//2-u//2-j)%41) for j,(u,v) in enumerate(zip(x,z),1)]
        assert [k for k in KEYS if all((k[0]*a+k[1]*b)%41==c
                for a,b,c in [equations[0],equations[t]])]==[KEYS[p]]
        report.append([name,n,t,p,i,mode,hist])
    counts={str(n):pair_types(n) for n in (26,29)}
    print(counts,max(report,key=lambda r:r[2]),flush=True)
    write(OUT/'direction.json',dict(cpu=time.process_time()-start,native=float(out[-1]),
                                   counts=counts,results=report))


if __name__=='__main__':run()
