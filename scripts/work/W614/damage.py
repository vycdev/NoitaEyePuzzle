"""Outer bound, independent brute checks and prefix barrier."""
from draws import *
import subprocess,itertools,time

def tiny(w):
    # Directly enumerate alternatives and error masks
    shape=lambda w:tuple(v-(v>u) for u,v in zip(w,w[1:]))
    best=[0]*len(w)
    z=shape(w)
    for trail in itertools.product(range(3),repeat=len(z)):
        full=(w[0],)+trail
        if any(u==v for u,v in zip(full,trail)):continue
        for mask in itertools.product(range(2),repeat=len(z)):
            if all(x==y or e or f for x,y,e,f in zip(z,shape(full),mask,(0,)+mask)):
                d=sum(mask)
                best[d]=max(best[d],hamming([full],[w]))
    return list(itertools.accumulate(best,max))

def main():
    start=time.process_time()
    jobs=[]
    expected=[]
    for w in itertools.product(range(3),repeat=6):
        if any(u==v for u,v in zip(w,w[1:])):continue
        jobs.append([5,3,w[0],5,*w[1:]])
        expected.append(tiny(w))
    checks=[]
    for i,c in enumerate(generate(sources()[0],'development',False)):
        for k,q in enumerate(running.PAIRS):
            w=emit(c['plain'],(*q,c['key'][2]))
            if not samples.full(w):continue
            u=sum(abs(y-x)==1 for b in w for x,y in zip(b[24:-2],b[25:-1]))
            z=running.ranks([b[:25] for b in w])
            errors=[]
            for pair in running.PAIRS:
                if pair==q:continue
                decoded=[running.restore(row,pair) for row in z]
                assert decoded==[b[1:] for b in audit.invert([b[:25] for b in w],(*pair,0))]
                errors.append(hamming(decoded,[b[1:25] for b in c['plain']]))
            checks.append([i,k,u,min(errors)])
            chain=sum([[-1-b[24],*b[25:]] for b in w],[])
            jobs.append([len(chain),83,0,50,*chain])
    lines=subprocess.check_output([str(BULK/'damage')],text=True,input='\n'.join(' '.join(map(str,j)) for j in jobs)).splitlines()
    native=float(lines.pop())
    values=[list(map(int,l.split())) for l in lines]
    assert values[:len(expected)]==expected
    for row,v in zip(checks,values[len(expected):]):
        assert len(v)==51
        row.extend([v[20],next((i for i,x in enumerate(v) if x>=199),51),v[-1]])
    print('extremes',[(min(x),max(x)) for x in zip(*checks)],native)
    write(OUT/'damage.json',dict(records=checks,tiny=len(expected),cpu=[time.process_time()-start,native]))
if __name__=='__main__':main()
