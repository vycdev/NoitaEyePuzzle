"""Minimum endpoint disagreements over both books, and opening collisions."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations, product
import json
import random
import subprocess
from time import perf_counter
import numpy as np
import packing as p
import independent as v

BINS = ['D9','D','any']
EXES = ['offsets','replay_offsets']


def task(m,start,d):
    y = m[start:] if d is None else v.read_slots(d,start,m)
    n = 4*len(y)//3
    return n,(2 if d is None else 1),y[::3],y[2::3]


def calculate(exe,text,jobs):
    lines = [text,str(len(jobs))]
    for n,m,L,R in jobs:
        assert len(L)==(n+3)//4 and len(R)==n//4 and len(text)>=n>=4
        lines.append(' '.join(map(str,[n,m]+L+R)))
    a = subprocess.run([p.TEMP/exe],input=('\n'.join(lines)+'\n').encode(),
                       check=True,capture_output=True)
    data = np.frombuffer(a.stdout,dtype=np.uint8)
    sizes = [len(text)-job[0]+1 for job in jobs]
    assert len(data)==sum(sizes)
    return np.split(data,np.cumsum(sizes)[:-1]),float(a.stderr)


def run_both(text,jobs):
    with ThreadPoolExecutor(max_workers=2) as pool:
        (a,t),(b,u)=list(pool.map(lambda exe:calculate(exe,text,jobs),EXES))
    for x,y in zip(a,b):
        assert np.array_equal(x,y)
    return a,[t,u]


def slow(s,job):
    n,m,L,R = job
    total=0
    for letters,slots in [(s[::4],L),(s[3::4],R)]:
        def loss(a,b,base,exception):
            deficit=[]
            for x in set(a):
                counts = Counter(j for i,j in zip(a,b) if i==x)
                weights = sorted(counts.values(),reverse=True)
                deficit.append((sum(weights[base:]),sum(weights[base:base+exception])))
            return sum(d for d,_ in deficit)-max(z for _,z in deficit)
        total+=max(loss(letters,slots,3*m,m),loss(slots,letters,m,0))
    return total


def common_limit(x,y,start):
    # States are sets of special labels still sufficient for every disjunction seen.
    states = {frozenset()}
    prev = frozenset()
    for r,(a,b) in enumerate(zip(x[start:],y[start:]),1):
        diff = frozenset([a,b]) if a!=b else frozenset()
        if diff and diff!=prev:
            options=[prev,diff] if prev else [diff]
            states={s|opt for s in states for opt in options if len(s|opt)<=4}
            if not states:
                return r
        prev=diff
    return None


def independent_limit(x,y,start):
    needs=[]
    def cover(mask):
        if mask.bit_count()>4:
            return False
        for a,b in needs:
            if (mask&a)!=a and (mask&b)!=b:
                return cover(mask|a) or cover(mask|b)
        return True
    for c in range(start,min(len(x),len(y))):
        if x[c]==y[c]:
            continue
        block=(1<<x[c])|(1<<y[c])
        if c==start or x[c-1]==y[c-1]:
            needs.append((block,block))
        elif x[c]!=y[c-1] or y[c]!=x[c-1]:
            needs.append((block,(1<<x[c-1])|(1<<y[c-1])))
        if not cover(0):
            return c-start+1
    return None


def checks(wires):
    rng=random.Random(p.SEED)
    text=''.join(rng.choices('AABBCDEEF',k=288))
    jobs=[]
    for n in [8,12,24,44,74,129,160,181]:
        for m,width in product([1,2],[1,2,6,9,83]):
            jobs.append((n,m,rng.choices(range(width),k=(n+3)//4),rng.choices(range(width),k=n//4)))
    res,_=run_both(text,jobs)
    for job,a in zip(jobs,res):
        assert a.tolist()==[slow(text[i:i+job[0]],job) for i in range(len(a))]
    tiny=0
    # Exhaust every ordered pair of length-four slot paths over four slots
    # that agree after merging one pair, under every initial omission.
    for a,b in combinations(range(4),2):
        paths=defaultdict(list)
        for z in product(range(4),repeat=4):
            paths[tuple(a if j==b else j for j in z)].append(z)
        for top in range(5):
            d=[top]+[c for c in range(5) if c!=top]
            for group in paths.values():
                for x,y in combinations(group,2):
                    i=v.write_slots(d,[12],x)
                    j=v.write_slots(d,[8],y)
                    assert common_limit(i,j,1) is None and independent_limit(i,j,1) is None
                    tiny+=1
    plants=flips=0
    for lang,book in enumerate(p.books()):
        for start in [1,3]:
            alphabet=p.ALPHA[lang]
            for adjacent in [False,True]:
                d=rng.sample(range(83),83)
                q=rng.sample(range(82),82)
                abc=rng.sample(alphabet,27)
                dup=q.index(q[81]-1 if q[81] else 1) if adjacent else rng.randrange(81)
                loc=rng.randrange(len(book)-200)
                s=book[loc:loc+200]
                x=''.join(chr(65+abc.index(c)) for c in s)
                trials=[]
                records=[]
                ms=[]
                for m in wires:
                    n=4*(len(m)-start)//3
                    r=[abc.index(c) for c in s[:n]]
                    codes=p.pack(r,lang,rng.choices([0,1],k=150),dup)
                    wire=p.w.enc_sd(d,p.apply(codes,q),start,m[:start])
                    assert v.convert(codes,lang,dup)==r
                    ms.append(wire)
                    for deck in [d,None]:
                        trials.append(task(wire,start,deck))
                    plants+=1
                for u,vv in combinations(ms,2):
                    f=common_limit(u,vv,start)
                    assert f==independent_limit(u,vv,start)
                    # A shorter padded final value may use fewer shared trits.
                    n=4*(min(len(u),len(vv))-start)//3
                    if f is not None:
                        print("positive tail",start,n,f,3*n//4)
                    assert f is None or f>3*n//4
                scores,_=run_both(x,trials)
                assert all(a[0]==0 for a in scores)
                for k in [1,4,16,50]:
                    z=list(x)
                    for j in rng.sample(range(len(x)),k):
                        z[j]='B' if z[j]=='A' else 'A'
                    scores,_=run_both(''.join(z),trials)
                    assert all(a[0]<=k for a in scores)
                    flips+=1
    return dict(tiny=tiny,scalar_checks=sum(map(len,res)),plants=plants,edited_packets=flips)


def joins(text,offsets,prefix,limits,lengths):
    # Group by exact forced prefix. Use pairwise forbidden extensions.
    table=[]
    for ids in offsets:
        q=defaultdict(list)
        for i in ids:
            q[text[i:i+prefix]].append(i)
        table.append(q)
    common=set.intersection(*(set(t) for t in table))
    total=0
    passing=0
    for key in sorted(common):
        for idx in product(*(t[key] for t in table)):
            total+=1
            if total>5000000:
                return dict(capped=True,checked=total-1,passing=passing)
            ok=True
            for (a,b),fail in zip(combinations(range(3),2),limits):
                if fail is None:
                    continue
                need=(4*fail+2)//3
                if need<=min(lengths[a],lengths[b]):
                    if text[idx[a]:idx[a]+need]==text[idx[b]:idx[b]+need]:
                        ok=False
                        break
            passing+=ok
    # Independent sorted bytes, fixed-width strings for prefix joins. Test
    # forbidden prefixes letter by letter through the first unequal character.
    bykey=defaultdict(lambda:[[],[],[]])
    for h,ids in enumerate(offsets):
        v0=0
        for i in ids:
            v0=int.from_bytes(text[i:i+prefix].encode(),'big')
            bykey[v0][h].append(i)
    assert sum(all(a) for a in bykey.values())==len(common)
    n=good=0
    for ranges in bykey.values():
        if not all(ranges):
            continue
        for idx in product(*ranges):
            n+=1
            for (a,b),fail in zip(combinations(range(3),2),limits):
                if fail is not None:
                    l=min(lengths[a],lengths[b])
                    j=prefix
                    while j<l and text[idx[a]+j]==text[idx[b]+j]:
                        j+=1
                    if 3*j//4>=fail:
                        break
            else:
                good+=1
    assert (total,passing)==(n,good)
    return dict(common=len(common),before=total,passing=passing)


def run(wires,decks):
    data={}
    for lang,s in enumerate(p.books()):
        text=''.join(chr(65+p.ALPHA[lang].index(c)) for c in s)
        jobs=[task(w,start,decks.get(k)) for start in [1,3] for k in BINS for w in wires]
        result,times=run_both(text,jobs)
        name=['EN','FI'][lang]
        r=dict(times=times,size=len(s),windows=sum(map(len,result)))
        data[name]=r
        for start,k in product([1,3],BINS):
            a,result=result[:9],result[9:]
            subset,jobs=jobs[:9],jobs[9:]
            lengths=[job[0] for job in subset]
            indices=[np.flatnonzero(c==0).tolist() for c in a]
            mins=[int(c.min()) for c in a]
            row=dict(minima=mins,total=sum(mins),zeros=list(map(len,indices)),lengths=lengths)
            for i,g in [(0,24),(6,20)]:
                limits=[]
                for x,y in combinations(wires[i:i+3],2):
                    f=common_limit(x,y,start)
                    assert f==independent_limit(x,y,start)
                    limits.append(f)
                prefix=4*(g-start+1)//3
                row['triple'+str(i)]=dict(failures=limits,prefix=prefix,
                    **joins(text,indices[i:i+3],prefix,limits,lengths[i:i+3]))
            print(name,start,k,row,flush=True)
            r[str(start)+k]=row
        print(name,times,flush=True)
    return data


if __name__=='__main__':
    t=perf_counter()
    wires,decks,_=p.inputs()
    out=dict(controls=checks(wires))
    print(out,flush=True)
    out.update(run(wires,decks))
    out['seconds']=round(perf_counter()-t,3)
    print(out['seconds'])
    p.save('offsets.json',out)
