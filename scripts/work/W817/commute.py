"""Transfer test in finite noncyclic abelian groups, plus a small boundary case."""
import time
from howell import *


def plus(r,t,u,v):
    return ((r//v+t//v)%u)*v+(r%v+t%v)%v


def grid(rand,a,u,v):
    n=u*v
    r=rand.sample(range(n),a)
    # First two letters supply the two standard generators. Pick their
    # readers among positions they vacate, then order the rest.
    for j,d in enumerate([v,1]):
        k=next(k for k in range(j,a) if r[k] not in {plus(t,d,u,v) for t in r})
        r[j],r[k]=r[k],r[j]
    steps=[v,1]
    for x in range(2,a):
        while True:
            d=rand.randrange(n)
            if r[x] not in {plus(t,d,u,v) for t in r}:
                steps.append(d)
                break
    assert {plus(j*v,k,u,v) for j in range(u) for k in range(v)}==set(range(n))
    assert math.lcm(u,v)<n
    direct=[bytes([plus(t,d,u,v) if t<n else t for t in range(83)]) for d in steps]
    sigma=rand.sample(range(83),83)
    moves=[bytes(sigma[m[sigma.index(t)]] for t in range(83)) for m in direct]
    R=[sigma[j] for j in r]
    assert all(m.index(j) not in R for m,j in zip(moves,R))
    assert all(p[q[j]]==q[p[j]] for p,q in itertools.combinations(moves,2) for j in range(83))
    b=bytes(rand.sample(range(83),83))

    def encode(t):
        deck=b
        at=0
        w=[]
        for x in t:
            w.append(deck[R[x]])
            assert w[-1]==b[sigma[plus(r[x],at,u,v)]]
            deck=bytes(deck[j] for j in moves[x])
            at=plus(at,steps[x],u,v)
        assert not edits.has_double(w)
        return bytes(w)
    return encode


def limitation():
    for n in range(3,8):
        s=list(itertools.permutations(range(n)))
        for p,q in itertools.product(s,s):
            if p.index(0)<2 or q.index(1)<2 or all(p[q[j]]==q[p[j]] for j in range(n)):
                continue
            for L in range(3,9):
                for seq in itertools.product(range(2),repeat=L):
                    deck=tuple(range(n))
                    out=[]
                    for x in seq:
                        out.append(deck[x])
                        deck=tuple(deck[j] for j in (p,q)[x])
                    assert not edits.has_double(out)
                    code=screen(2,bytes(seq),[0],[bytes(out)],True)[0][0]
                    if code==1:
                        return dict(n=n,readers=[0,1],p=p,q=q,text=seq,wire=out)
    raise AssertionError('no limitation example')


def run():
    start=time.process_time()
    count=0
    for a,(book,starts,_) in books().items():
        rand=rng(('commute',a))
        for u,v in [(9,9),(4,20)]:
            for j in range(12):
                encode=grid(rand,a,u,v)
                o=rand.sample(starts[:-60],2)
                ts=[book[idx:idx+n] for idx,n in zip(o,[98,118])]
                ws=tuple(encode(t) for t in ts)
                assert screen(a,book,[o],ws)[0][0]<=0
                assert crt(a,book,[o],ws)==[0]
                for idx,w,t in zip(o,ws,ts):
                    assert screen(a,book,[idx],[w])[0][0]<=0
                    assert crt(a,book,[idx],[w])==[0]
                    assert close(a,t,w,True)[1]>0
                count+=1
    case=limitation()
    print(count,case)
    save('commute.json',dict(pairs=count,limitation=case,cpu=time.process_time()-start))


if __name__=='__main__':
    run()
