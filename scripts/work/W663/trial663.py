"""From root run python3 -B scripts/work/W663/trial663.py."""
import hashlib, json, math, random, sys, time
from collections import Counter, defaultdict
from pathlib import Path
from fractions import Fraction
sys.path.insert(0,'scripts/work/W576')
import screen576 as w
old = w.old
OUT = Path('results/work/W663')


def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(
        f'W663|{arm}|{i}'.encode()).digest(),'big'))


def save(name,obj):
    data=json.dumps(obj,separators=(',',':'))+'\n'
    assert len(data)<2**20
    (OUT/(name+'.json')).write_text(data)


def inputs():
    x,h,runs=old.load()
    obs=[tuple(x[p][a:b]) for p,a,b in runs]
    sampler=old.n_sampler(x,runs)
    def draw(arm,i):
        packet=sampler(rng(arm,i))
        y=[m[:] for m in x]
        for (p,a,b),s in zip(runs,packet):
            y[p][a:b]=s
        assert old.legal(y)
        for p,m in enumerate(y):
            assert sorted(m)==sorted(x[p])
            assert all(m[i]==x[p][i] for i in h[p])
        return packet
    return obs,draw,[(old.names[p],a,b) for p,a,b in runs]


def detail(s):
    d=defaultdict(list)
    for i,e in enumerate(zip(s,s[1:])):
        d[e].append(i)
    return [[u,v,k] for (u,v),k in sorted(d.items()) if len(k)>1]


def gaps(s):
    prev={}
    t=0
    for j,e in enumerate(zip(s,s[1:])):
        if e in prev:
            t+=j-prev[e]
        prev[e]=j
    # Alternative radix representation and first/last positions
    a=[s[j]*83+s[j+1] for j in range(len(s)-1)]
    last={e:i for i,e in enumerate(a)}
    first={a[j]:j for j in reversed(range(len(a)))}
    assert t==sum(last.values())-sum(first.values())
    return t


def tiny():
    counts=w.exact_check()
    rows=[]
    for i,s in enumerate(((0,1,0,1,0,2,0),(0,1,0,2,0,1,2,1),
                          (0,1,0,1,0,2,0,1,0,2,0))):
        trails=sorted(old.exact(s))
        g=rng('audit',i)
        sam=old.EulerSampler(s)
        h=Counter(tuple(sam.draw(g)) for _ in range(5000*len(trails)))
        assert set(h)==set(trails)
        assert all(abs(n-5000)<6*math.sqrt(5000) for n in h.values())
        rows.append(dict(s=s,counts=[h[t] for t in trails],scores=list(map(gaps,trails))))
    return dict(exhaustive=counts,actual=rows)


class Packet:
    def __init__(self,seq):
        self.sam=list(map(old.EulerSampler,seq))
        self.den=math.lcm(*(max(1,len(s)-1) for s in seq))
        self.weights=[self.den//max(1,len(s)-1) for s in seq]

    def score(self,seq):
        return sum(m*gaps(s) for s,m in zip(seq,self.weights))

    def draws(self,g,n):
        for _ in range(n):
            z=[tuple(a.draw(g)) for a in self.sam]
            yield self.score(z),z


def trial(seq,arm,i,B):
    packet=Packet(seq)
    chosen=None
    if arm=='pos':
        pool=list(packet.draws(rng('pick',i),256))
        chosen=max(range(256),key=lambda j:pool[j][0])
        t,seq=pool[chosen]
        assert t==packet.score(seq)
        packet=Packet(seq)
    t=packet.score(seq)
    hist=Counter(v for v,z in packet.draws(rng(arm+'D',i),B))
    ge=sum(n for v,n in hist.items() if v>=t)
    return dict(selected=chosen,T=str(Fraction(t,packet.den)),local=list(map(gaps,seq)),
                gaps=sum(len(k)-1 for s in seq for u,v,k in detail(s)),ge=ge,ties=hist[t],
                B=B,p=(ge+1)/(B+1),call=20*(ge+1)<=B+1,
                min=min(hist),max=max(hist),distinct=len(hist),den=packet.den)


def census(obs,runs):
    rows=[]
    for s,r in zip(obs,runs):
        n=w.support.count(s)
        row=dict(span=r,support=n,edges=detail(s),observed=gaps(s))
        if n<=100000:
            h=Counter(gaps(t) for t in w.support.trails(s))
            assert sum(h.values())==n
            row.update(enumerated=n,hist=sorted(h.items()))
        elif not row['edges']:
            row.update(hist=[[0,n]])
        else:
            gen=old.EulerSampler(s)
            g=rng('witness',len(rows))
            for _ in range(100):
                t=gen.draw(g)
                if gaps(t)!=gaps(s):
                    row.update(witness=t,alternative=gaps(t))
                    break
            assert 'witness' in row
        rows.append(row)
    return rows


if __name__=='__main__':
    start=time.monotonic()
    checks=tiny()
    obs,draw,runs=inputs()
    rows=census(obs,runs)
    assert any('alternative' in r for r in rows)
    save('census',dict(checks=checks,rows=rows,seconds=time.monotonic()-start))
    print(checks,rows[8],flush=True)
    data={}
    for arm,source in [('pos','base'),('neg','neg')]:
        data[arm]=[trial(draw(source,i),arm,i,199) for i in range(24)]
        print(arm,sum(r['call'] for r in data[arm]),time.monotonic()-start,flush=True)
    data['eye']=trial(obs,'eye',0,999)
    data['seconds']=time.monotonic()-start
    save('trial',data)
    print(data['eye'],data['seconds'])
