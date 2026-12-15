"""Practice only. Determine which alternative words fail peer requirements."""
from collections import Counter
import itertools, json, math, random, subprocess, time
from inputs import C, CTRL, GEN, OUT, STOPS, W, save
from controls import practice
from positive import audit


def masks(cases, route):
    queue=[]
    for n,G,samp,stop,rows,words in cases:
        queue.append(f'{n} {G} {samp} {stop} {len(rows)} {len(words[0])} {len(words)}')
        queue.extend(' '.join(map(str,[len(row)]+row)) for row in rows)
        queue.extend(' '.join(map(str,w)) for w in words)
    lines=iter(subprocess.check_output([GEN/'peers',str(route)],text=True,
                                      input='\n'.join(queue)+'\n').splitlines())
    out=[]
    for n,_,_,_,_,words in cases:
        vals=[]
        for _ in words:
            v=list(map(int,next(lines).split()))
            assert len(v)==2*n
            vals.append([a+(b<<64) for a,b in zip(v[::2],v[1::2])])
        out.append(vals)
    label,cpu=next(lines).split()
    assert label=='cpu' and not list(lines)
    return out,float(cpu)


def check(cases):
    a,t=masks(cases,0)
    b,u=masks(cases,1)
    assert a==b
    return a,[t,u]


def lower(sizes):
    unit=math.lcm(*range(1,len(sizes)+1))
    return (sum(unit//x.bit_length() for x in sizes)+unit-1)//unit


def verify(sizes,book):
    counts=Counter(book)
    assert all(v&(1<<(counts[x]-1)) for v,x in zip(sizes,book))
    assert lower(sizes)<=len(counts)


def tiny():
    rng=random.Random('813/peers')
    cases=[]
    for n in range(3,7):
        for sampler in 'RF':
            for length in (1,2,3):
                rows=[[rng.randrange(n) for _ in range(2+length)] for _ in range(2)]
                for G in range(1,n+1):
                    cases.append((n,G,sampler,rng.choice(STOPS),rows,
                                  list(itertools.product(range(n),repeat=length))))
    output,cpu=check(cases)
    pairs=fits=0
    for (n,G,samp,stop,rows,words),tested in zip(cases,output):
        parts=[p for p in CTRL.set_partitions(n) if len(set(p))==G]
        # Independent literal selection of each copy from each start.
        ok={}
        for p in parts:
            state=stop
            for t in range(len(rows[0])):
                state=C.nxt(state)
                for a in range(n):
                    order=[p[(a+j)%n] for j in range(n)]
                    good=set()
                    for x in set(order):
                        loc=[j for j,y in enumerate(order) if x==y]
                        good.add(loc[C.rnd(state,len(loc)) if samp=='R' else len(loc)*state//W.P])
                    ok[tuple(p),t,a]=good
        for w,sizes in zip(words,tested):
            visits=[]
            for row in rows:
                b=0
                for t,y in enumerate(row):
                    a=(b+w[t%len(w)])%n
                    visits.append((t,a,y))
                    b=(a+y)%n
            for p in parts:
                pairs+=1
                if all(y in ok[tuple(p),t,a] for t,a,y in visits):
                    fits+=1
                    verify(sizes,p)
    return dict(pairs=pairs,fits=fits,cpu=cpu)


def screens(lines,route):
    requests=[]
    for v in lines:
        n,L=int(v[0]),int(v[4])
        requests.append(' '.join(v[:7]+['3']+v[8:-L-n]))
    output=iter(subprocess.check_output([GEN/'ordered',str(route),'15'],
                input='\n'.join(requests)+'\n',text=True).splitlines())
    result=[]
    cpu=0
    for v in lines:
        words=[]
        while True:
            x=next(output).split()
            if x[0]!='word':break
            words.append(tuple(map(int,x[1:])))
        assert x[0]==v[4] and len(set(words))==len(words)==int(x[2])
        assert next(output).startswith('end ')
        cpu+=float(next(output).split()[1])
        result.append(sorted(words))
    assert not list(output)
    return result,cpu


def main():
    start=time.process_time()
    control=tiny()
    print(control,flush=True)
    inputs=[v.split() for v in practice(return_inputs=True)]
    left,t=screens(inputs,0)
    right,u=screens(inputs,1)
    assert left==right
    reference=json.loads((OUT/'active0.json').read_text())['cells']
    cases=[]
    for v,words,c in zip(inputs,left,reference):
        assert len(words)==c[3]
        rows=[]
        data=iter(map(int,v[8:]))
        for _ in range(int(v[3])):
            rows.append([next(data) for _ in range(next(data))])
        cases.append((int(v[0]),int(v[6]),v[2],int(v[1]),rows,words))
    masks_by_case,cpu=check(cases)
    report=[]
    for i,((n,G,samp,stop,rows,words),output,v) in enumerate(zip(cases,masks_by_case,inputs)):
        w=tuple(map(int,v[-n-int(v[4]):-n]))
        book=list(map(int,v[-n:]))
        verified=audit(rows,stop,samp,w,book,G)
        verify(output[words.index(w)],book)
        other=Counter(lower(a) for a,b in zip(output,words) if b!=w)
        unresolved=sum(x for k,x in other.items() if k<=G)
        report.append(dict(i=i,G=G,words=len(words),verified=verified,
                           other_bounds=other,unresolved=unresolved))
        if other:print(report[-1])
    record=dict(tiny=control,screen_cpu=[t,u],peer_cpu=cpu,cells=report,
                python_cpu=time.process_time()-start)
    assert max(a+b+c+record['python_cpu'] for a,b,c in zip([t,u],cpu,control['cpu']))<90
    save('peers',record)
    print([t,u],cpu,record['python_cpu'],sum(c['unresolved'] for c in report))


if __name__=='__main__':
    main()
