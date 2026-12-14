"""Distance in letters alone, without relaxing the emissions of spaces."""
from collections import defaultdict
from itertools import product
import json
import random
import subprocess
import sys
import tempfile
import time

from checks import emit
from edit import TMP, build, distance, packet, run, ticket
import inputs as inp


def tiny(exe):
    m,n=5,3
    d = bytes([4,1,3,2,0])
    names = bytes([1,4,0])
    q = bytes([4,0,3,1,2])
    b = inp.Bank(names,q,[q[k:]+q[:k] for k in range(m)])
    text = bytes([1,0,1,1,1,0,0])
    items, expected = [],[]
    wires = list(map(bytes,product(range(m),repeat=4)))
    digits = {w:i for i,w in enumerate(map(bytes,product(range(n),repeat=4)))}
    # All words, including those with no letters and adjacent spaces.
    for e,safe in product(range(3),range(2)):
        bywire = defaultdict(dict)
        for word in digits:
            cost = distance(word.replace(bytes([2]),b''),text)
            if cost>e:
                continue
            for key in product(*(b.direct[safe][p] for p in names)):
                wire = emit(d,names,b,word,dict(zip(names,key)))
                bywire[wire].setdefault(word,(cost,set()))[1].add(key)
        for i,u in enumerate(wires):
            v = wires[(i*27+13)%len(wires)] if i%2 else u
            items.append(ticket(b,names,d,safe,e,[u,v]))
            A,B = bywire[u],bywire[v]
            costs = [cx+cy for cx,a in A.values() for cy,c in B.values() if a&c]
            expected.append([len(A),len(B),len(A)*len(B),len(costs),min(costs,default=999),0])
    rows,elapsed = run(exe,packet(m,n,6,text,items))
    assert len(rows)==len(expected)
    for r,goal in zip(rows,expected):
        assert [r[3],r[8],*r[10:]] == goal
    return dict(packets=len(rows),placements=sum(x[3] for x in expected),seconds=elapsed)


def plants(exe,n,text,tables):
    rng = random.Random(696)
    items = []
    gap=bytes([n-1])
    raw=inp.source(n)[0]
    for i,b in enumerate(b for b in tables.values() if b.n==n):
        safe=i%2
        names=inp.namings(n,b.read)[(i//2)%4]
        key={p:rng.choice(b.direct[safe][p]) for p in names}
        for e in [0,2]:
            seq=[]
            for j,L in enumerate((24,20)):
                if not e:
                    # An ordinary source window is in the single-space subset.
                    s=raw[(i+1)*150:(i+1)*150+L]
                else:
                    w=bytearray(text[:L-4] if not j else text[-(L-4):])
                    w[0]=(w[0]+1)%(n-1)
                    w[-1]=(w[-1]+1)%(n-1)
                    s=gap+w[:4]+gap*2+w[4:]+gap
                assert len(s)==L
                seq.append(s)
            ct=[emit(inp.D,names,b,w,key) for w in seq]
            items.append(ticket(b,names,inp.D,safe,e,ct,seq))
        if i>=7:
            break
    rows,sec=run(exe,packet(83,n,26,text,items))
    assert len(items)==len(rows) and all(v[11] and not v[13] for v in rows)
    return dict(plants=len(rows),seconds=sec)


def main(n):
    start=time.perf_counter()
    def left():
        return max(.01,1200-(time.perf_counter()-start))
    TMP.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TMP) as work:
        exe=build(work,'gaps')
        meta=dict(n=n,toy=tiny(exe))
        print(meta,flush=True)
        tables,_=inp.banks()
        text=inp.source(n)[0].replace(bytes([n-1]),b'')
        meta['positive']=plants(exe,n,text,tables)
        print(meta['positive'],flush=True)
        rows,_=inp.selected(tables)
        wire,_=inp.panels()
        ct=[wire[0][:24],wire[1][:20]]
        single={(i,j):p for i,j,p,_ in json.loads((inp.OUT/'spacing.json').read_text())['rows']}
        safeids={r['tag']:r['idx'] for r in rows if r['safe']}
        ids=[]
        items=[]
        for r in rows:
            b=tables[r['tag']]
            if r['safe'] or b.n!=n:
                continue
            for j,names in enumerate(inp.namings(n,b.read)):
                ids.append((r['idx'],r['tag'],j))
                for e in [0,2]:
                    items.append(ticket(b,names,inp.D,0,e,ct))
        meta.update(planned=len(ids),completed=[],safe_rechecks=[],timeout=False)
        try:
            data,sec=run(exe,packet(83,n,26,text,items),left())
            assert len(data)==len(items)
            meta['scan_s']=sec
        except subprocess.TimeoutExpired as err:
            data=[list(map(int,s.split())) for s in (err.stdout or b'').split(b'\n')[:-1]]
            meta['timeout']=True
        todo=[]
        for (i,tag,j),z,v in zip(ids,data[::2],data[1::2]):
            assert all(z[side*5]>=u[0] and z[side*5+3]>=u[1]
                       for side,u in enumerate(single[i,j]))
            assert all(v[f]>=z[f] for f in (0,3,5,8))
            meta['completed'].append([i,j,z[0],z[5],*v[:4],*v[5:9],*v[10:]])
            if tag in safeids and (v[3] or v[8]):
                todo.append((tag,j))
        if todo and not meta['timeout']:
            tasks=[ticket(tables[tag],inp.namings(n,tables[tag].read)[j],inp.D,1,2,ct)
                   for tag,j in todo]
            out,_=run(exe,packet(83,n,26,text,tasks),left())
            for (tag,j),v in zip(todo,out):
                meta['safe_rechecks'].append([safeids[tag],j,*v[:4],*v[5:9],*v[10:]])
        meta['total_s']=time.perf_counter()-start
        inp.save(f'gaps{n}.json',meta)
        print(n,len(meta['completed']),meta['total_s'],meta['timeout'])


if __name__=='__main__':
    main(int(sys.argv[1]))
