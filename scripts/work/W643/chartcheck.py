from run import *
from math import gcd
from itertools import product

def functions(label,p):
    typ,k,r,t,b,c=label
    if typ==4:
        return [(x+b,c*((x-r)**2-t)%p) for x in range(p)]
    if typ==3:
        return [(pow(x+r,k,p)+b,c) for x in range(p)]
    return [(x**k+r*x+t*x*x+b,c) for x in range(p)]

def table(label,p):
    return [[p if not h else (a+(0 if h==p else b*pow(h,-1,p)))%p
             for h in range(p+1)] for a,b in functions(label,p)]

def charts(p):
    for b,c in product(range(p),range(1,p)):
        yield 0,1,0,0,b,c
        for r in range(p):
            yield 1,2,r,0,b,c
            for t in range(p):
                yield 2,3,r,t,b,c
                if pow(t,(p-1)//2,p)==p-1:yield 4,1,r,t,b,c
                if t>3 and gcd(t,p-1)==1:yield 3,t,r,0,b,c

def walk(w,h,tab):
    for x in w:h=tab[x][h]
    return h

def verify(forward,back,s,p):
    counts=[l for l in forward if l.startswith('total')]
    assert counts==back and len(counts)==10
    hits=set()
    for l in forward:
        if l.startswith('total'):continue
        typ,dir_,k,r,t,b,c,h,y=map(int,l.split()[1:])
        arg=(typ,k,r,t,b,c)
        tab=table(arg,p)
        assert all(walk(w[::1-2*dir_],h,tab)==y for w in s)
        hits.add((arg,dir_,h,y))
    assert len(hits)==len(forward)-10
    for i,line in enumerate(counts):
        typ,d,n,*tail=map(int,line.split()[1:])
        assert typ==i//2 and d==i%2
        expected=[1,p,p*p,p*sum(gcd(k,p-1)==1 for k in range(4,p)),p*(p-1)//2][typ]
        assert n==expected*(p-1)*p*(p+1)
        assert tail[-1]==sum(label[0]==typ and r==d for label,r,_,_ in hits)
    return hits

def tiny(i,options,p=7):
    r=rng('chart',i)
    key=r.choice([v for v in options if v[0]==i%5])
    h,y=r.randrange(p+1),r.randrange(p+1)
    direction=i//5
    words=[]
    for j in range(9):
        for trial in range(1000):
            w=[r.randrange(p) for _ in range(4+j%5)]
            if walk(w,h,options[key])==y:break
        else:raise ValueError
        words.append(w[::1-2*direction])
    expect=set()
    for d in range(2):
        s=[w[::1-2*d] for w in words]
        for label,tab in options.items():
            for x in range(p+1):
                end=walk(s[0],x,tab)
                for w in s[1:]:
                    if walk(w,x,tab)!=end:break
                else:expect.add((label,d,x,end))
    assert (key,direction,h,y) in expect
    a,b=[subprocess.check_output([TMP/(exe+'7')],input=common.wire(words),text=True).splitlines()
         for exe in ('charts','chartback')]
    assert verify(a,b,words,p)==expect
    return len(expect)

def run_checks():
    t=time.monotonic()
    options={arg:table(arg,7) for arg in charts(7)}
    controls=[tiny(i,options) for i in range(10)]
    print(controls,flush=True)
    a,b=[(TMP/(exe+'.out')).read_text().splitlines() for exe in ('charts','chartback')]
    verify(a,b,frame(common.data(),2),83)
    out=dict(controls=controls,tiny_charts=len(options),counts=a,seconds=time.monotonic()-t)
    print(out)
    (OUT/'charts.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':run_checks()
