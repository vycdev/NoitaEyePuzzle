from windows import *
from collections import Counter


def convolve(x,y):
    out=Counter()
    for i,a in x.items():
        for j,b in y.items():out[i+j]+=a*b
    return out


def tiny_checks(data):
    from itertools import product
    tiny=[]
    for label in product(range(3),repeat=7):
        if any(x==y for x,y in zip(label,label[1:])): continue
        row=[66,65]*12+[5+30*x for x in label]
        data.extend([len(row),0,29]+row)
        tiny.append(row)
    # Both programs receive the same exhaustive tiny controls.
    base=subprocess.check_output([BULK/'trails'],input=data).decode().splitlines()[:-1]
    check=subprocess.check_output([BULK/'assign'],input=data).decode().splitlines()[:-1]
    assert len(base)==len(check)==192
    assert [s.split(' ',1)[1] for s in base]==[s.split(' ',1)[1] for s in check]
    del data[64*136*82:]


def main(mode='trails'):
    previous={'trails':None,'pruned':'trails','merge':'pruned','assign':'pruned'}[mode]
    if previous:
        old=read(OUT/(previous+'.json'))
        wanted={tuple(r[:4]) for r in old['results'] if r[4]=='cap'}
        wanted.update((e['index'],e['p'],e['q'],e['n']) for e in old['examples'])
    if mode=='merge':
        easy=next(r for r in read(OUT/'trails.json')['results'] if r[:4]==[0,31,31,29])
        wanted.add(tuple(easy[:4]))
    start=time.process_time()
    books,counts,replay=sources()
    cases=generate(books,'development',False)
    tables=running.tables_for(counts)
    data=bytearray()
    for a,b in KEYS:
        for t in range(136):
            labels=audit.chart(a,b,t%41)
            data.extend(labels[(d-17*t)%82] for d in range(82))
    if mode=='assign':tiny_checks(data)
    jobs=[]
    for i,c in enumerate(cases):
        for p,key in enumerate(KEYS):
            wire=emit(c['plain'],(*key,c['key'][2]))
            if not samples.full(wire):continue
            prefixes=[r[:25] for r in wire]
            for q,rival in enumerate(KEYS):
                x=audit.invert(prefixes,(*rival,0))
                assert max(map(max,x))==max(max(running.restore(row,rival)) for row in running.ranks(prefixes))
                for n in ([26,29] if i<2 else [29]):
                    if previous:
                        if (i,p,q,n) not in wanted:continue
                    elif max(map(max,x))>=n:continue
                    jobs.append((i,p,q,n,wire))
                    for row in wire:
                        data.extend([len(row),q,n]+row)
    print(len(jobs),flush=True)
    lines=subprocess.check_output([BULK/mode],input=data).decode().splitlines()
    assert len(lines)==9*len(jobs)+1
    nodes=0
    results=[]
    best={}
    for j,(i,p,q,n,wire) in enumerate(jobs):
        hist=Counter({0:1})
        twin=[]
        for line in lines[9*j:9*j+9]:
            if line=='CAP':
                hist=None
                break
            info,raw=line.split('|',1)
            count,*terms=info.split()
            nodes+=int(count)
            dist={int(k):int(v) for k,v in (term.split(':') for term in terms)}
            hist=convolve(hist,dist)
            twin.append([ord(x)-33 for x in raw])
        if hist is None:
            results.append([i,p,q,n,'cap'])
            continue
        top=max(hist,default=-1)
        matched=sum(v for d,v in hist.items() if d>=199)
        results.append([i,p,q,n,top,sum(hist.values()),matched])
        if top>=0:
            assert hamming(twin,wire)==top
            alt=audit.invert(twin,(*KEYS[q],0))
            assert max(map(max,alt))<n and emit(alt,(*KEYS[q],0))==twin
        if matched:
            assert samples.check_null(wire,twin)==top
            if i not in best or top>best[i][0]:
                best[i]=(top,p,q,n,twin)
    extra={}
    if previous:
        cross=[]
        for r in old['results']:
            if r[4]!='cap' and tuple(r[:4]) in wanted:
                got=next(x for x in results if x[:4]==r[:4])
                cross.append([r,got])
                assert got==r or (mode=='merge' and got[4]=='cap')
        if mode=='merge':
            assert easy in results
            extra['cross']=cross
    examples=[]
    for i,(d,p,q,n,twin) in sorted(best.items()):
        selected=running.solve(twin,tables)
        audit.verify(twin,selected,replay)
        print('Example',i,d,p,q,n,flush=True)
        if selected['offer']:
            for row in selected['offer']['text']:print(''.join(running.ABC[x] for x in row))
        else:print('Abstained')
        examples.append(dict(index=i,d=d,p=p,q=q,n=n,wire=twin,selected=selected))
    print(nodes,Counter((r[0],r[3],r[4]=='cap') for r in results))
    write(OUT/(mode+'.json'),dict(cpu=time.process_time()-start,native=float(lines[-1]),
                                nodes=nodes,results=results,examples=examples,**extra))


if __name__=='__main__':main()
