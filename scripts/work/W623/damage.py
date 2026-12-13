from windows import *
from collections import Counter


def constant(books):
    data=bytearray()
    for a,b in KEYS:
        for t in range(1,136):
            labels=audit.chart(a,b,t%41)
            data.extend(labels[(d-17*t)%82] for d in range(82))
    rows=[(name,n,s) for name,r in bands(books) for n,s in r.items()]
    for name,n,s in rows:
        data.extend(bytes(c+65 for c in s)+b'\n')
    lines=subprocess.check_output([BULK/'runs'],input=data).decode().splitlines()
    assert len(lines)==len(rows)+1
    examples=[]
    for line,(name,n,s) in zip(lines,rows):
        j,width,p,i,t,*hist=map(int,line.split())
        assert sum(hist)==64*(len(s)-97)
        z=running.mix(s[i+1:i+t+width],KEYS[p])
        assert len({(z[u-1]+17*u)%82 for u in range(t,t+width)})==1
        examples.append([name,n,width,p,i,t,hist])
    return dict(cpu=float(lines[-1]),rows=examples)


def compute(books):
    cases=generate(books,'development',False)
    jobs=[]
    data=bytearray()
    for j,c in enumerate(cases):
        for p,k in enumerate(KEYS):
            wire=emit(c['plain'],(*k,c['key'][2]))
            if not samples.full(wire):continue
            jobs.append((j,p,wire))
            for row in wire:data.extend(row)
    lines=subprocess.check_output([BULK/'damage'],input=data).decode().splitlines()
    assert len(lines)==len(jobs)+1
    report=[]
    for (j,p,wire),line in zip(jobs,lines):
        score,cost,raw=line.split(' ')
        assert len(raw)==1027
        edited=[]
        offset=0
        for parent in wire:
            n=len(parent)
            row=[ord(x)-33 for x in raw[offset:offset+n]]
            assert row[:25]==parent[:25] and row[-1]==parent[-1]
            assert all(x!=y for x,y in zip(row,row[1:]))
            edited.append(row)
            offset+=n
        key=(*KEYS[p],cases[j]['key'][2])
        alt=audit.invert(edited,key)
        assert hamming(alt,cases[j]['plain'])==int(cost)<=20
        assert hamming(wire,edited)==int(score)
        assert emit(alt,key)==edited
        report.append([j,p,int(score),int(cost),samples.full(edited),digest(dumps(edited))])
    return dict(cpu=float(lines[-1]),results=report)


if __name__=='__main__':
    start=time.process_time()
    books=sources()[0]
    runs=constant(books)
    print(max(r[2] for r in runs['rows']),flush=True)
    stats=compute(books)
    print(Counter(r[2] for r in stats['results']))
    write(OUT/'damage.json',dict(cpu=time.process_time()-start,runs=runs,stats=stats))
