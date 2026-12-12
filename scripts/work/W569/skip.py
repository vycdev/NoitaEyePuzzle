"""Partial equality projections, with independent reverse-index replay."""
from itertools import combinations
from collections import Counter
import json
import subprocess
import time
from log import OUT, data, tags, rng
from panelcheck import inputs


def native(jobs):
    buf=''.join(' '.join(map(str,[len(t),len(v),max(t)+1,*t,*v]))+'\n' for t,v in jobs)
    q=subprocess.run(['generated/work_W569/skip'],input=buf,text=True,capture_output=True,check=True)
    ans=[list(map(int,l.split())) for l in q.stdout.splitlines()]
    assert len(ans)==len(jobs)
    return ans


def backward(t,v):
    # For every partial projection retain all possible final positions
    # of each reverse prefix in an integer bit set. Free cells via index gaps.
    bits=Counter()
    for i,c in enumerate(v[::-1]):
        bits[c]|=1<<i
    order=sorted(bits,key=lambda x:-bits[x].bit_length())
    counts=Counter(t)
    keys=[x for x in sorted(counts) if x!=-1]
    pool={x:[bits[c] for c in order if bin(bits[c]).count('1')>=counts[x]] for x in keys}
    chains={h:[(i,x) for i,x in enumerate(reversed(t)) if 0<=x<=h] for h in keys}
    nodes=0
    def visit(masks):
        nonlocal nodes
        nodes+=1
        if nodes>10_000_000:
            raise TimeoutError
        if masks:
            pos=-1
            prev=-1
            for i,x in chains[len(masks)-1]:
                available=masks[x] & (-1<<(pos+i-prev))
                if not available:
                    return False
                pos=(available & -available).bit_length()-1
                prev=i
            if pos+len(t)-prev>len(v):
                return False
        if len(masks)==len(keys):
            return len(t)<=len(v)
        return any(visit(masks+[b]) for b in pool[len(masks)])
    try:
        return int(visit([])),nodes
    except TimeoutError:
        return -1,nodes


def projection(t,k):
    top=[x for x,n in Counter(t).most_common(k)]
    return [top.index(x) if x in top else -1 for x in t]


def checks():
    jobs=[]
    truth=[]
    for i in range(300):
        r=rng('gaps',i)
        n=r.randrange(4,14)
        v=r.choices(range(5),k=n)
        t=projection(r.choices(range(4),k=r.randrange(2,n+1)),r.randrange(1,5))
        pairs=[(i,j) for i,j in combinations(range(len(t)),2) if t[i]>=0 and t[i]==t[j]]
        truth.append(int(any(all(v[p[i]]==v[p[j]] for i,j in pairs) for p in combinations(range(n),len(t)))))
        jobs.append((t,v))
    for i in range(24):
        r=rng('subseq',i)
        seq=tags(list(inputs().values())[i%3])
        v=[]
        abc=r.sample(range(65),len(set(seq)))
        for x in seq:
            if r.random()<.7:
                v.append(r.choice([x for x in range(65,83) if x not in v[-1:]]))
            v.append(abc[sorted(set(seq)).index(x)])
        jobs.append((projection(seq,6),v))
        truth.append(1)
    for (t,v),a,(b,_) in zip(jobs,truth,native(jobs)):
        assert a==b==backward(t,v)[0]


def compute(seq,v):
    rows=[]
    for h in range(1,7):
        t=projection(seq,h)
        (a,na),(b,nb)=native([(t,v),(t[::-1],v[::-1])])
        row=dict(k=h,answer=a,forward=na,reverse=nb)
        c,nc=backward(t,v)
        row.update(bits=nc)
        assert a==b==c!=-1,(row,b,c)
        rows.append(row)
        print(row,flush=True)
        if not a:
            break
    return rows


if __name__=='__main__':
    start=time.monotonic()
    checks()
    d=data()
    v=sum([w[1:] for w in d],[])
    out={}
    for name,ws in inputs().items():
        seq=tags(ws)
        print(name,flush=True)
        out[name]=dict(top=Counter(seq).most_common(6),rows=compute(seq,v))
    out['seconds']=time.monotonic()-start
    (OUT/'skip.json').write_text(json.dumps(out,indent=2)+'\n')
