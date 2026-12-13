"""Find small impossible sets of repetitions even with unrestricted extra cells."""
import itertools as it
import time, json
from collections import Counter
import crib as c
from replay import controls,raw


def powers(s):
    for k in range(len(s)+1):
        yield from it.combinations(s,k)


def domains(t,y):
    # Skip count must never decrease between any two required cells.
    gap=len(y)-len(t)
    out={}
    for v,n in Counter(t).items():
        if n<2: continue
        ii=[i for i,z in enumerate(t) if z==v]
        choices=[]
        for w in set(y):
            for jj in it.combinations([j for j,z in enumerate(y) if z==w],n):
                d=[j-i for i,j in zip(ii,jj)]
                if 0<=d[0] and d[-1]<=gap and sorted(d)==d:
                    choices.append(tuple(zip(ii,d)))
        out[v]=choices
    return out


def compatible(p,q):
    return all((i-j)*(x-y)>=0 for i,x in p for j,y in q)


def feasible(d,need):
    if not need: return True
    v=min(need,key=lambda x:len(d[x]))
    rest=[x for x in need if x!=v]
    for choice in d[v]:
        z={x:[q for q in d[x] if compatible(choice,q)] for x in rest}
        if all(z.values()) and feasible(z,rest): return True
    return False


def chronological(t,y,subset):
    # Scan forced slots from left to right, enforcing ties directly at their indices.
    slots=[i for i,v in enumerate(t) if v in subset]
    def visit(k,start,labels):
        if k==len(slots): return True
        i=slots[k]
        v=t[i]
        start+=i-(slots[k-1]+1 if k else 0)
        if v in labels:
            try: j=y.index(labels[v],start,len(y)-len(t)+i+1)
            except ValueError: return False
            return visit(k+1,j+1,labels)
        seen=set()
        for j in range(start,len(y)-len(t)+i+1):
            if y[j] in seen: continue
            seen.add(y[j])
            if y[j:].count(y[j])<t.count(v): continue
            if visit(k+1,j+1,{**labels,v:y[j]}): return True
        return False
    return visit(0,0,{})


def oracle():
    r=c.rng('tiny',1)
    n=0
    for _ in range(500):
        t=r.choices('ABCD',k=r.randrange(3,9))
        y=r.choices(range(4),k=len(t)+r.randrange(5))
        d=domains(t,y)
        for sub in powers(d):
            ok=any(all(len({z for a,z in zip(t,w) if a==v})==1 for v in sub)
                   for w in it.combinations(y,len(t)))
            assert ok==feasible(d,sub)==chronological(t,y,sub)
            n+=1
    return n


def plants(bs):
    for h,t in enumerate(bs):
        for i in range(1,25):
            r=c.rng('gaps'+str(h),i)
            y=[]
            for j,a in enumerate(t):
                y.extend(range(100+j*6,100+j*6+r.randrange(6)))
                y.append(a)
            d=domains(t,y)
            assert feasible(d,list(d)) and chronological(t,y,d)
            v=r.choice(list(d))
            # At exact length, one replaced copy breaks the required equality.
            z=list(t)
            z[z.index(v)]='?'
            assert not feasible(domains(t,z),[v]) and not chronological(t,z,[v])


def run(t,y):
    d=domains(t,y)
    bad=[]
    counts=Counter()
    for sub in powers(d):
        if any(s.issubset(sub) for s in bad): continue
        ok=feasible(d,sub)
        if not ok: bad.append(set(sub))
        else: counts[len(sub)]+=1
    minbad=min(map(len,bad),default=None)
    shortest=[''.join(sorted(s)) for s in bad if len(s)==minbad]
    for s in shortest:
        assert not chronological(t,y,s)
    return dict(domains={x:len(v) for x,v in d.items()},sizes=counts,
                free=len(d)-max(counts),minimal=len(bad),shortest=shortest)


if __name__=='__main__':
    start=time.monotonic()
    rows=raw()
    bs=controls(0,'E',rows)[2]
    plants(bs)
    result=dict(tiny=oracle(),plants=[72,72])
    for m,t in zip(c.MODES,bs):
        out=result[m]={}
        for k,y in rows.items():
            o=out[k]=run(t,y)
            print(m,k,o['free'],o['shortest'],flush=True)
    result['seconds']=time.monotonic()-start
    (c.OUT/'insertions.json').write_text(json.dumps(result,indent=1)+'\n')
