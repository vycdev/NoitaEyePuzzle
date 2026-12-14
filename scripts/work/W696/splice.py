"""Supply at most three arbitrary book fragments per side, with no reset."""
from collections import Counter, defaultdict
from itertools import product
import random
import subprocess
import sys
import tempfile
import time

from checks import emit
from edit import TMP,build,packet,ticket,signature
import inputs as inp


def run(exe,raw,limit):
    before=time.perf_counter()
    task=subprocess.run([exe],input=raw,stdout=subprocess.PIPE,timeout=limit,check=True)
    records=[list(map(int,x.split())) for x in task.stdout.splitlines()]
    assert all(len(x)==23 for x in records)
    for x in records:
        assert sum(x[5:8])==x[3] and sum(x[13:16])==x[11] and sum(x[16:19])==x[20]
    return records,time.perf_counter()-before


def toy(exe):
    n,m=3,5
    words={}
    source=bytes([0,2,2,1,1,2,0])
    # Literal enumeration of all seven possible interior break masks
    # plus the no-break case for a four-character output.
    for w in map(bytes,product(range(n),repeat=4)):
        costs=[]
        for mask in product([0,1],repeat=3):
            cuts=[0]+[j+1 for j,v in enumerate(mask) if v]+[4]
            if all(w[i:j] in source for i,j in zip(cuts,cuts[1:])):
                costs.append(sum(mask))
        words[w]=min(costs)
    d,read,Q=bytes([2,4,0,3,1]),bytes([0,1,3]),bytes([4,1,3,0,2])
    b=inp.Bank(read,Q,[Q[i:]+Q[:i] for i in range(5)])
    wires=list(map(bytes,product(range(5),repeat=4)))
    batch=[]
    want=[]
    for e,safe in product(range(3),range(2)):
        bywire=defaultdict(dict)
        for word,cost in words.items():
            if cost>e:
                continue
            for key in product(*(b.direct[safe][p] for p in read)):
                y=emit(d,read,b,word,dict(zip(read,key)))
                bywire[y].setdefault(word,(cost,set()))[1].add(key)
        for i,u in enumerate(wires):
            v=wires[(27*i+19)%len(wires)] if i%2 else u
            batch.append(ticket(b,read,d,safe,e,[u,v]))
            A,B=bywire[u],bywire[v]
            costs=[(a,bw) for a,x in A.values() for bw,z in B.values() if x&z]
            counts=Counter(max(a,bw) for a,bw in costs)
            want.append([len(A),signature(A),len(B),signature(B),
                         *[counts[j] for j in range(3)],len(A)*len(B),len(costs),
                         min((a+bw for a,bw in costs),default=999),0])
    out,sec=run(exe,packet(5,3,6,source,batch),100)
    assert len(out)==len(want)
    for r,w in zip(out,want):
        assert r[3:5]+r[11:13]+r[16:]==w
    return dict(packets=len(out),pairs=sum(x[20] for x in out),seconds=sec)


def plants(exe,text,tables,n):
    rng=random.Random(696)
    items=[]
    for i,b in enumerate(b for b in tables.values() if b.n==n):
        safe=i%2
        names=inp.namings(n,b.read)[(i//2)%4]
        key={p:rng.choice(b.direct[safe][p]) for p in names}
        for e in range(3):
            w=[]
            for L in (24,20):
                if not e:
                    buf=text[:L]
                elif e==1:
                    k=(1,L//2,L-1)[i%3]
                    buf=text[-k:]+text[:L-k]
                else:
                    k,h=(1,L-2) if i%2 else (6,6)
                    buf=text[-k:]+text[:h]+text[3000:3000+L-k-h]
                w.append(buf)
            ct=[emit(inp.D,names,b,w,key) for w in w]
            items.append(ticket(b,names,inp.D,safe,e,ct,w))
        if i>=7:
            break
    out,sec=run(exe,packet(83,n,26,text,items),250)
    assert len(out)==len(items) and all(x[20]>0 and not x[-1] for x in out)
    return dict(packets=len(out),seconds=sec)


def main(n):
    start=time.perf_counter()
    def left():
        return max(.01,1000-(time.perf_counter()-start))
    TMP.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TMP) as work:
        exe=build(work,'splice')
        meta=dict(n=n,toy=toy(exe))
        print(meta,flush=True)
        tables,_=inp.banks()
        text=inp.source(n)[0]
        meta['positive']=plants(exe,text,tables,n)
        print(meta['positive'],flush=True)
        rows,_=inp.selected(tables)
        wire,_=inp.panels()
        ct=[wire[0][:24],wire[1][:20]]
        safeids={r['tag']:r['idx'] for r in rows if r['safe']}
        ids=[]
        items=[]
        for r in rows:
            b=tables[r['tag']]
            if r['safe'] or b.n!=n:
                continue
            for j,names in enumerate(inp.namings(n,b.read)):
                ids.append((r['idx'],r['tag'],j))
                items.append(ticket(b,names,inp.D,0,2,ct))
        meta.update(planned=len(ids),completed=[],safe_rechecks=[],timeout=False)
        try:
            data,sec=run(exe,packet(83,n,26,text,items),left())
            assert len(data)==len(items)
            meta['scan_s']=sec
        except subprocess.TimeoutExpired as err:
            data=[list(map(int,s.split())) for s in (err.stdout or b'').split(b'\n')[:-1]]
            meta['timeout']=True
        def summary(i,j,v):
            return [i,j,v[0],*v[5:8],v[8],*v[13:]]
        todo=[]
        for (i,tag,j),v in zip(ids,data):
            assert not v[5] and not v[13]
            meta['completed'].append(summary(i,j,v))
            if tag in safeids and (v[3] or v[11]):
                todo.append((tag,j))
        if todo and not meta['timeout']:
            tasks=[ticket(tables[tag],inp.namings(n,tables[tag].read)[j],inp.D,1,2,ct)
                   for tag,j in todo]
            out,_=run(exe,packet(83,n,26,text,tasks),left())
            for (tag,j),v in zip(todo,out):
                meta['safe_rechecks'].append(summary(safeids[tag],j,v))
        meta['total_s']=time.perf_counter()-start
        inp.save(f'splice{n}.json',meta)
        print(n,len(meta['completed']),meta['total_s'],meta['timeout'])


if __name__=='__main__':
    main(int(sys.argv[1]))
