"""Run erasure certificates and independently check support quotas."""
import itertools as it
import time, json, subprocess
from collections import Counter
import link as c


def pack(a,b,rows):
    s=a[0]+b[0]
    types=sorted(set(s))
    fields=[len(a[0]),len(s),len(types)]+[1+types.index(v) for v in s]+list(map(int,a[1]+b[1]))+[len(rows)]
    for x in rows:fields+=[len(x)]+x
    return ' '.join(map(str,fields))


def coverage(a,b,x,y,keep):
    n=len(x)
    s=a[0]+b[0]; w=x+y
    ii=[i for i in range(len(s)) if keep[i]=='1']
    if c.base.code([s[i] for i in ii])!=c.base.code([w[i] for i in ii]):return -1
    eq=[(i,j) for i in ii if i<n for j in ii if j>=n and s[i]==s[j]]
    outside=len({j for i,j in eq if a[1][i] and b[1][j-n]})
    lock=any(not a[1][i] and not b[1][j-n] for i,j in eq)
    return 0 if outside<4 else 1+int(lock)


def check(a,b,rows,lines):
    calls=int(next(lines))
    grades=[]
    for arm in range(3):
        best,*parts=next(lines).split()
        best=int(best)
        hist=list(map(int,next(lines).split()))
        freq=dict(zip(hist[::2],hist[1::2]))
        assert max(freq)==best
        if best>=0:
            p,j,q,k=map(int,parts[:4]);keep=parts[-1]
            x=rows[p][j:j+len(a[0])];y=rows[q][k:k+len(b[0])]
            assert keep.count('1')==best and coverage(a,b,x,y,keep)>=arm
        grades.append(dict(best=best,first=parts,scores=freq))
    return dict(calls=calls,grades=grades)


def tiny():
    for i in range(1,151):
        r=c.rng('mask',i)
        a,b=[(r.choices('ABC',k=5),[False]+[True]*4) for _ in range(2)]
        rows=[r.choices(range(4),k=5) for _ in range(2)]
        if i%5==0:
            b=a
            rows=[[ord(v)-65 for v in a[0]]]*2
        yield a,b,rows


def verify_small(a,b,rows,stats):
    freq=[Counter() for _ in range(3)]
    for x,y in it.permutations(rows):
        best=[-1]*3
        for z in range(1024):
            keep=f'{z:010b}'
            arm=coverage(a,b,x,y,keep)
            for k in range(arm+1):best[k]=max(best[k],keep.count('1'))
        for i,k in enumerate(best):freq[i][k]+=1
    assert freq==[g['scores'] for g in stats['grades']]


def quota(a,b,rows):
    # Enumerate independently supported positions and directly check every
    # four-target choice, with or without a common lock witness.
    s,f=a;t,g=b
    free=[(i,j) for i,v in enumerate(s) if f[i] for j,u in enumerate(t) if g[j] and v==u]
    lock=[(i,j) for i,v in enumerate(s) if not f[i] for j,u in enumerate(t) if not g[j] and v==u]
    def windows(n):
        return [(p,x[j:j+n]) for p,x in enumerate(rows) for j in range(len(x)+1-n)]
    one=windows(len(s));two=windows(len(t))
    counts=[0,0]
    for p,x in one:
        for q,y in two:
            if p==q:continue
            hits={j for i,j in free if x[i]==y[j]}
            if len(hits)<4:continue
            z={j for i,j in lock if x[i]==y[j]}
            ok=False
            for ids in it.combinations(sorted(hits),4):
                if c.base.code([t[j] for j in ids])!=c.base.code([y[j] for j in ids]):continue
                ok=True
                if any(c.base.code([t[j] for j in ids+(k,)])==c.base.code([y[j] for j in ids+(k,)]) for k in z):
                    counts[1]+=1;break
            counts[0]+=ok
    return counts


def run(cases):
    raw=str(len(cases))+'\n'+'\n'.join(pack(*case) for case in cases)
    itlines=iter(subprocess.check_output(['generated/work_W621/masks'],input=raw.encode()).decode().splitlines())
    data=[check(*case,itlines) for case in cases]
    assert not list(itlines)
    return data


if __name__=='__main__':
    start=time.monotonic()
    cases=list(tiny())
    for case,r in zip(cases,run(cases)):verify_small(*case,r)
    print('tiny pass',time.monotonic()-start,flush=True)
    rows=c.base.eyes()
    cases=[(a,b,rows) for a,b in c.menu(c.source())]
    data=run(cases)
    for case,r in zip(cases,data):
        print(r,flush=True)
        a,b,_=case
        total=sum((len(x)+1-len(a[0]))*(len(y)+1-len(b[0])) for x,y in it.permutations(rows,2))
        assert all(sum(g['scores'].values())==total for g in r['grades'])
        assert quota(*case)==[total-g['scores'].get(-1,0) for g in r['grades'][1:]]
    (c.OUT/'masks.json').write_text(json.dumps(dict(arms=data,seconds=time.monotonic()-start),indent=1)+'\n')
