"""Independent integer-threshold proof by enumerating every possible label set.
No matching/cover lemma in this verifier. Witness output is a numerical stress
control only, not a row sampler or a fitted key.
"""
from itertools import product
from collections import Counter
import subprocess
from model import S,P,M,Budget,base,save,pm,rewind,sha,pop_shuffle,MENU,holds,POLICIES
from census import BIN


def offers(x,n,r,D):
    u,v=divmod((n-r)*x+r*(P//2),P)
    return [k for k in (u-1,u,u+1) if 0<=k<n and -D<=v-(k-u)*P<=P-1+D]


def negative(D):
    xs=[S]
    states=Counter()
    peak=0
    lookup={}
    def possible(n,r,f,h,e):
        nonlocal peak
        key=n,r,f,h,e
        if key in lookup:
            return lookup[key]
        while e>=len(xs):
            xs.append(rewind(xs[-1]))
        start=set()
        for terminal in offers(xs[e],n,r,D):
            if terminal==h:
                continue
            masks={0}
            for offset in range(1,4097):
                d=e+offset
                if any(m.bit_count()==81-f for m in masks):
                    start.add(d)
                if d>=len(xs):
                    xs.append(rewind(xs[-1]))
                draws=offers(xs[d],n,r,D)
                masks={mask|(0 if j==h else 1<<j) for mask in masks for j in draws if j!=terminal}
                masks={m for m in masks if m.bit_count()<=81-f}
                peak=max(peak,len(masks))
                if not masks:
                    break
            else:
                raise TimeoutError('terminal cap')
        lookup[key]=start
        return start
    for a,k,h,r,f,m,s in MENU:
        n=82+(h!='plain')
        support={m-1+s}
        for depth,skip in enumerate(reversed(holds(k,h)),1):
            support=set().union(*(possible(n,r,f,skip,e) for e in support))
            if not support:
                states[depth]+=1
                break
        assert not support
    return dict(bound=D,first_empty=states,distinct_windows=len(lookup),max_masks=peak,span=len(xs))


def positive(words):
    D,a,k,r,f,pol,g,d,*tail=words
    seed=S*pow(M,-d,P)%P
    initial=d
    seqs=[]
    errors=[]
    lengths=[]
    x=seed
    for h,(end,t) in zip(holds(k,POLICIES[pol]),zip(*[iter(tail)]*2),strict=True):
        n=82+(h is not None)
        options=[]
        for _ in range(d-end):
            x=pm(x)
            options.append(offers(x,n,r,D))
        assert t in options.pop() and t!=h
        found=None
        for draws in product(*options):
            if t not in draws and len(set(draws)-{h})==81-f:
                found=draws+(t,)
                break
        assert found
        order={}
        for i,j in enumerate(found):
            assert len(order)<82-f
            state=S*pow(M,-d+1+i,P)%P
            value=(n-r)*state+r*(P//2)
            v=value//P
            diff=max(j*P-value,0)+min((j+1)*P-1-value,0)
            assert abs(diff)<=D and (value+diff)//P==j
            if diff:
                errors.append([d-1-i,v,j,diff])
            if j!=h:
                order[j]=None
        if f:
            missed,=set(range(n))-set(order)-{h}
            order[missed]=None
        assert len(order)==82 and x==S*pow(M,-end,P)%P
        seqs.append(bytes(order))
        lengths.append(d-end)
        d=end
    assert max(abs(v[3]) for v in errors)==D
    assert d==g and sum(lengths)+g==initial
    m=a if g<81 else 82
    assert pop_shuffle(x,m,g+1-m)[0]==S
    assert base.deal(S)[2][74:]==base.check_deal()['c0']
    return dict(seed=seed,setting=[a,k,r,f,pol,g],lengths=lengths,errors=errors,
                raw_sha256=sha(b''.join(seqs)))


def tiny():
    data=subprocess.run([BIN/'radius_tiny'],stdout=subprocess.PIPE,text=True,check=True)
    return int(data.stdout)


def run():
    b=Budget()
    tests=tiny()
    source=subprocess.run([BIN/'radius_checked'],stdout=subprocess.PIPE,check=True,text=True)
    probes=[]
    rows={}
    for line in source.stdout.splitlines():
        key,*data=line.split()
        if key=='threshold':
            D=int(data[0])
        elif key=='route':
            rows[int(data[0])]=list(map(int,data))
        elif key=='probe':
            probes.append([*map(int,data[:-1]),float(data[-1])])
    assert probes[0][0]==(P+16383)//16384 and probes[0][1]==0
    cert=positive(rows[D])
    ref=negative(D-1)
    print(tests,D,D/P,len(cert['errors']),ref,b.report(),flush=True)
    save('radius',dict(tiny=tests,D=D,probes=probes,witness=cert,negative=ref,time=b.report()))


if __name__=='__main__':
    run()
