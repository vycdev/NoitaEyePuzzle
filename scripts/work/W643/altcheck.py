from run import *

def step(h,x,b,c,p):
    return p if h==0 else (x+b+(c*pow(h,-1,p) if h<p else 0))%p

def walk(w,h,arg,p):
    for i,x in enumerate(w):
        j=2*(i%2)
        h=step(h,x,*arg[j:j+2],p)
    return h

def valid(y,z,p):
    return any((z if z==p else z*a%p)==y for a in range(1,p))

def control(i,p):
    r=rng('alt',i)
    arg=[r.randrange(p),r.randrange(1,p),r.randrange(p),r.randrange(1,p)]
    h,y=[r.randrange(p+1) for _ in range(2)]
    z=r.choice([v for v in range(p+1) if valid(y,v,p)])
    s=[]
    for n in common.LENGTHS:
        for _ in range(500):
            w=[r.randrange(p) for _ in range(6+(n-1)%2)]
            if walk(w,h,arg,p)==(z if len(w)%2 else y):break
        else:raise ValueError
        s.append(w[::-1] if i%2 else w)
    return s,(i%2,*arg,h,y,z)

def brute(s,p):
    import itertools
    seen=set()
    for r in range(2):
        words=[w[::1-2*r] for w in s]
        for arg in itertools.product(range(p),range(1,p),range(p),range(1,p)):
            for h in range(p+1):
                g={}
                for w in words:
                    k=len(w)%2
                    end=walk(w,h,arg,p)
                    if g.setdefault(k,end)!=end:break
                else:
                    seen.add((r,*arg,h,g[0],g[1]))
    return seen

def compare(s,p,forward,back):
    def read(lines):
        return [tuple(map(int,l.split()[1:])) for l in lines]
    pairs=read(l for l in forward if l.startswith('pair'))
    matches=read(l for l in back if l.startswith('match'))
    assert sorted(x[:-2] for x in pairs)==sorted(matches)
    for r,b,c,d,e,h,y,z,f,g in pairs:
        assert valid(y,z,p)==f
        assert (valid(step(y,66,b,c,p),step(z,66,d,e,p),p) if r else f)==g
        for w in s:assert walk(w[::1-2*r],h,[b,c,d,e],p)==[y,z][len(w)%2]
    n=(p*(p-1))**2*(p+1)
    assert len(forward)==len(pairs)+2 and len(back)==len(matches)+2
    for r in range(2):
        assert any(l.startswith(f'prefix {r} {n} ') for l in forward)
        assert any(l.startswith(f'checked {r} {n} ') for l in back)
    return set(matches)

def main():
    t=time.monotonic()
    hits=[]
    for i in range(24):
        p=3 if i<12 else 5
        s,key=control(i,p)
        f,b=[subprocess.check_output([TMP/(exe+str(p))],text=True,input=common.wire(s)).splitlines()
             for exe in ('alternate','altback')]
        actual=compare(s,p,f,b)
        assert actual==brute(s,p) and key in actual
        hits.append(len(actual))
    print(hits,flush=True)
    f,b=[(TMP/name).read_text().splitlines() for name in ('alt','other')]
    seen=compare(frame(common.data(),2),83,f,b)
    out=dict(positive_counts=hits,forward=f,backward=b,seconds=time.monotonic()-t)
    print(out)
    (OUT/'alternate.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
