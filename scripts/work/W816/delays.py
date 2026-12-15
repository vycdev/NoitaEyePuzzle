"""Independent draw consumption on each panel before its first nonreset row."""
from itertools import product
from pairs import *

def tiny(proc):
    r=rng('start-tiny')
    cases=Counter()
    for _ in range(480):
        n,d=r.randint(2,5),r.randint(2,4)
        matrix=[[[r.randrange(16) if r.random()<.75 else 15 for j in range(d)] for p in range(n)]
                for _ in range(r.randrange(1,8))]
        print(0,n,d,1,len(matrix),file=proc.stdin)
        for group in matrix:
            for row in group:print(*row,file=proc.stdin)
        proc.stdin.flush()
        out=list(map(int,proc.stdout.readline().split()))
        expected=[]
        for i,offsets in enumerate(product(range(d),repeat=n)):
            if all(any(all((rule[p][x]>>v)&1 for p,x in enumerate(offsets)) for v in range(4))
                   for rule in matrix):expected.append(i)
        assert out==expected
        cases[bool(out)]+=1
    return [cases[False],cases[True]]

def send(proc,c,w,limit,code=-1):
    print(c.A,c.frame,code,limit,file=proc.stdin)
    print(*c.C,file=proc.stdin)
    print(*c.B,file=proc.stdin)
    print(*c.tape,file=proc.stdin)
    for row in c.Q:print(*row,file=proc.stdin)
    print(len(w),file=proc.stdin)
    for msg in w:print(len(msg),*msg,file=proc.stdin)
    proc.stdin.flush()
    kind,*data=proc.stdout.readline().split()
    if kind=='reset':return dict(a=0,b=0,cpu=float(data[0]),reset=True)
    assert kind=='rows'
    record=dict(zip('local_pass count proof yes unknown nodes checked'.split(),map(int,data[:7])))
    assert record['count']==record['yes']+record['proof']+record['unknown']
    if record['count']==record['proof']:assert record['nodes']==record['checked']
    record.update(a=float(data[7]),b=float(data[8]),cpu=float(data[9]))
    return record

def controls(proc):
    stats=[]
    for cid in range(48):
        c=L.Cell(cid)
        r=rng('different-start',cid)
        m=c.A
        start=r.randrange(m+1)
        U,V=[[r.randrange(m) for i in range(83)] for j in (0,1)]
        code=0
        wires=[]
        for p,n in enumerate(lengths):
            d=p if p<c.frame+2 else r.randrange(c.frame+2)
            code=code*(c.frame+2)+d
            w=[B.C0[p],66,5][:c.frame]
            g=c.first_prev()
            h=None
            tape=iter(c.tape)
            for _ in range(d):next(tape)
            for t in range(n+1-c.frame):
                a=start if not t else (U[g]-V[h]+next(tape))%m
                slot=c.Q[a][r.choice(c.C)]
                h,g=g,c.B[slot+int(slot>=c.B.index(g))]
                w.append(g)
            wires.append(w)
        z=send(proc,c,wires,3,code)
        assert z['yes']
        stats.append(z['nodes'])
    return stats

def run(proc,samples,budget):
    start=process_time()
    table={}
    a=b=0.
    # Cache the complete twelve orientation/alphabet/frame banks by ID.
    banks=[L.Cell(i) for i in range(48)]
    for c in banks:
        for n in lengths:
            T=n-c.frame
            assert len({tuple(c.tape[j:j+T]) for j in range(c.frame+2)})==c.frame+2
    for i,(name,wires,decks) in enumerate(samples):
        rows=table[name]=[]
        for cid,c in enumerate(banks):
            c.B=decks[B.STARTS[c.start][0]]
            left=budget-max(a,b)-(process_time()-start)
            limit=max(0,min(left-1,.012+(left-2)/((len(samples)-i)*48-cid)))
            z=send(proc,c,wires,limit)
            z.update(cid=cid,total=(2+c.frame)**9)
            rows.append(z)
            a+=z['cpu']-z['b'];b+=z['cpu']-z['a']
        print(name,[sum(z.get(k,0) for z in rows) for k in ('local_pass','count','proof','unknown','yes')],
              process_time()-start,a,b,flush=True)
    return dict(cpu=[process_time()-start,a,b],packets=table)

if __name__=='__main__':
    I.prepare()
    with process('delays') as proc:
        report=dict(tiny=tiny(proc),practice=controls(proc))
        print(report,flush=True)
        w,_=public()
        cases=list(packets(w))
        for label,samples,limit in (('null',cases[:-1],36),('eyes',cases[-1:],200)):
            report[label]=run(proc,samples,limit)
            save('delays',report)
