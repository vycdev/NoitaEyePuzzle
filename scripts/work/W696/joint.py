"""Eight-fragment decision by two anchored searches. No keys completed."""
from collections import defaultdict, Counter
from itertools import product
import json
import random
import subprocess
import sys
import tempfile
import time

from checks import emit
from edit import TMP,build,packet,ticket
import inputs as inp


def run(exe,raw,limit):
    start=time.perf_counter()
    task=subprocess.run([exe],input=raw,stdout=subprocess.PIPE,timeout=limit,check=True)
    records=[list(map(int,x.split())) for x in task.stdout.splitlines()]
    assert all(len(x)==13 and x[3]==x[4]==sum(x[6:]) for x in records)
    return records,time.perf_counter()-start


def toy(exe):
    m,n=5,3
    d,read,Q=bytes([2,4,0,3,1]),bytes([0,1,3]),bytes([4,1,3,0,2])
    b=inp.Bank(read,Q,[Q[i:]+Q[:i] for i in range(5)])
    text=bytes([0,1,1,2,0])
    words={}
    for word in map(bytes,product(range(n),repeat=4)):
        costs=[]
        for mask in product([0,1],repeat=3):
            cuts=[0]+[j+1 for j,v in enumerate(mask) if v]+[4]
            if all(word[a:c] in text for a,c in zip(cuts,cuts[1:])):
                costs.append(len(cuts)-1)
        words[word]=min(costs)
    items=[]
    expected=[]
    conflicts=0
    for safe in [0,1]:
        supported=defaultdict(dict)
        for word,cost in words.items():
            for key in product(*(b.direct[safe][p] for p in read)):
                y=emit(d,read,b,word,dict(zip(read,key)))
                supported[y].setdefault(word,(cost,set()))[1].add(key)
        wires=list(map(bytes,product(range(m),repeat=4)))
        for i,u in enumerate(wires):
            v=wires[(i*27+13)%len(wires)] if i%2 else u
            for mode in [3,4]:
                items.append(ticket(b,read,d,safe,mode,[u,v]))
                X=supported[u]
                Y={w:t for w,t in supported[v].items() if t[0]<=(3 if mode==4 else 4)}
                hist=Counter(a+c for a,x in X.values() for c,y in Y.values() if x&y)
                conflicts+=len(X)*len(Y)-sum(hist.values())
                expected.append([len(Y if mode==4 else X),*[hist[k] for k in range(2,9)]])
    out,sec=run(exe,packet(5,3,4,text,items),100)
    assert len(out)==len(expected) and conflicts
    for r,w in zip(out,expected):
        assert not r[5] and [r[1],*r[6:]]==w
    return dict(packets=len(out),conflicts=conflicts,seconds=sec)


def plants(exe,text,n,banks):
    rng=random.Random(696)
    items=[]
    # Tiny real-source blocks bound the validation cost. Choose the most
    # restrictive provided menus so synthetic anchors have few distractors.
    b=min((b for b in banks.values() if b.n==n),key=lambda b:len(b.acts))
    for j,names in enumerate(inp.namings(n,b.read)):
        safe=j%2
        key={p:rng.choice(b.direct[safe][p]) for p in names}
        for mode in (3,4):
            cuts=[0,5,10,15,20,24] if mode==4 else [0,6,12,18,24]
            first=b''.join(text[200*i:200*i+v-u] for i,(u,v) in enumerate(zip(cuts,cuts[1:])))
            second=(text[:8] if j%2 else text[1200:1208])+text[1300:1306]+text[1400:1406]
            words=[first,second]
            ct=[emit(inp.D,names,b,w,key) for w in words]
            items.append(ticket(b,names,inp.D,safe,mode,ct,words))
    rows,sec=run(exe,packet(83,n,24,text,items),200)
    assert len(rows)==len(items) and all(v[4] and not v[5] for v in rows)
    return dict(packets=len(items),seconds=sec)


def main(n):
    start=time.perf_counter()
    def left():
        return max(.01,1200-(time.perf_counter()-start))
    TMP.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=TMP) as work:
        exe=build(work,'joint')
        meta=dict(n=n,toy=toy(exe))
        print(meta,flush=True)
        tables,_=inp.banks()
        text=inp.source(n)[0]
        meta['positive']=plants(exe,text[:1600],n,tables)
        print(meta['positive'],flush=True)
        rows,_=inp.selected(tables)
        lookup={r['idx']:r for r in rows}
        safeids={r['tag']:r['idx'] for r in rows if r['safe']}
        wire,_=inp.panels()
        ct=[wire[0][:24],wire[1][:20]]
        old=json.loads((inp.OUT/f'splice{n}.json').read_text())
        assert not old['timeout'] and not any(v[5] or v[8] for v in old['completed'])
        meta.update(timeout=False,arms={})
        for mode in [4,3]:
            queue=[(v[0],v[1]) for v in old['completed'] if mode==3 or v[9]]
            queue.sort(key=lambda t:lookup[t[0]]['actions'])
            if not queue:
                continue
            def entry(i,j):
                r=lookup[i]
                b=tables[r['tag']]
                return ticket(b,inp.namings(n,b.read)[j],inp.D,r['safe'],mode,ct)
            items=[entry(*key) for key in queue]
            arm=dict(planned=len(queue),completed=[],safe=[])
            meta['arms']['5+3' if mode==4 else '4+4']=arm
            try:
                data,sec=run(exe,packet(83,n,24,text,items),left())
                assert len(data)==len(items)
                arm['seconds']=sec
            except subprocess.TimeoutExpired as err:
                data=[list(map(int,s.split())) for s in (err.stdout or b'').split(b'\n')[:-1]]
                meta['timeout']=True
            todo=[]
            for (i,j),v in zip(queue,data):
                arm['completed'].append([i,j,*v])
                tag=lookup[i]['tag']
                if v[4] and tag in safeids:
                    todo.append((safeids[tag],j))
            if todo and not meta['timeout']:
                batch=[entry(*key) for key in todo]
                out,_=run(exe,packet(83,n,24,text,batch),left())
                arm['safe']=[[i,j,*v] for (i,j),v in zip(todo,out)]
            meta['total_s']=time.perf_counter()-start
            inp.save(f'joint{n}.json',meta)
            print(n,mode,len(data),meta['total_s'],meta['timeout'],flush=True)
            if meta['timeout']:
                break


if __name__=='__main__':
    main(int(sys.argv[1]))
