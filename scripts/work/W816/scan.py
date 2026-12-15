"""Complete affine column and clock screens. Distinct by actual column set."""
from pairs import *
import spacing
from itertools import product
from copy import copy

def catalogue(proc):
    allsets={}
    counts={}
    for m in (27,30):
        orbits,stats=spacing.catalogue(m)
        cols=[sorted((x+b)%82 for x in C) for a,rule,C,n in orbits for b in range(n)]
        assert len(cols)==stats['distinct']==len(set(map(tuple,cols)))
        print(0,m,0,len(cols),0,0,file=proc.stdin)
        for group in cols:print(*group,file=proc.stdin)
        allsets[m]=cols
        counts[m]=stats
    return allsets,counts

def submit(proc,c,w,mode,index,cap,limit,omitted=()):
    print(mode,c.A,c.frame,index,cap,limit,file=proc.stdin)
    print(*c.B,file=proc.stdin)
    print(*c.tape,file=proc.stdin)
    for row in c.Q:print(*row,file=proc.stdin)
    print(len(w),file=proc.stdin)
    for seq in w:print(len(seq),*seq,file=proc.stdin)
    if mode==7:print(omitted,file=proc.stdin)
    if mode==5:print(len(omitted),*omitted,file=proc.stdin)
    proc.stdin.flush()
    extra=[]
    fail=None
    while True:
        line=proc.stdout.readline().split()
        if line[0]=='sum':break
        if line[0]=='pair':
            fail=list(map(int,line[1:]))
            continue
        assert line[0]=='case'
        extra.append(list(map(int,line[1:])))
    keys='requested count barred reset local proof branched yes unknown nodes checked'.split()
    out=dict(zip(keys,map(int,line[1:12])))
    out.update(a=float(line[12]),b=float(line[13]),cpu=float(line[14]),extra=extra,cid=c.cid)
    if fail:out['fail']=fail
    assert out['count']==sum(out[k] for k in ('barred','reset','local','proof','yes','unknown'))
    return out

def plant(c,r):
    m=c.A
    first=r.randrange(m+1)
    U,V=[[r.randrange(m) for _ in range(83)] for j in range(2)]
    wires=[]
    for p,n in enumerate(lengths):
        w=[B.C0[p],66,5][:c.frame]
        prev=c.B[0] if c.frame==1 else w[-1]
        older=None
        for t in range(n+1-c.frame):
            q=first if t==0 else (U[prev]-V[older]+c.tape[t])%m
            j=r.randrange(m)
            deck=list(c.B)
            deck.remove(prev)
            older,prev=prev,deck[c.Q[q][c.C[j]]]
            w.append(prev)
        wires.append(w)
    return wires

def controls(proc,cat,mode):
    tests=[]
    for cid in (range(48) if mode==1 else IDS):
        s=L.Cell(cid)
        r=rng('extension',mode,cid)
        m=s.A
        if mode==1:
            a=r.choice([v for v in range(2,82) if len({v*x%82 for x in s.C})==m])
            b=r.randrange(82)
            c=spacing.change(s,a,b)
        else:
            c=copy(s)
            a,b=r.randrange(m),r.randrange(m)
            c.tape=[(a*v+b*i)%m for i,v in enumerate(s.tape)]
        w=plant(c,r)
        index=cat[m].index(sorted(c.C))
        z=submit(proc,c,w,3,index,3,2)
        assert z['yes']==1
        tests.append([cid,a,b,z['nodes']])
    return tests

def run(proc,mode):
    start=monotonic()
    I.prepare()
    cat,counts=catalogue(proc)
    practice=controls(proc,cat,mode)
    print('practice',mode,len(practice),max(x[-1] for x in practice),flush=True)
    w,_=public()
    cids=[i for i in range(48) if not i&2] if mode==1 else IDS
    report=dict(counts=counts,practice=practice,packets={},cpu={},distinct={})
    for cid in cids:
        c=L.Cell(cid)
        if mode==2:
            k=c.tape
            T=max(lengths)+1-c.frame
            normalized={tuple((a*(k[i]-k[1])+b*(i-1))%30 for i in range(1,T))
                        for a,b in product(range(30),repeat=2)}
            report['distinct'][cid]=len(normalized)
    costs=[0.,0.]
    for packet,(name,wires,decks) in enumerate(packets(w)):
        py=process_time()
        if name=='eyes':costs=[0.,0.]
        budget=((230,400) if mode==1 else (100,175))[name=='eyes']
        rows=report['packets'][name]=[]
        for j,cid in enumerate(cids):
            remaining=(1 if name=='eyes' else 16-packet)*len(cids)-j
            c=L.Cell(cid,decks)
            index=cat[c.A].index(sorted(c.C))
            cap=max(0,(budget-2-max(costs)-(process_time()-py))/remaining)
            z=submit(proc,c,wires,mode,index,cap,min(0.5,max(0.001,cap/12)))
            rows.append(z)
            costs[0]+=z['cpu']-z['b']
            costs[1]+=z['cpu']-z['a']
        elapsed=process_time()-py
        costs=[x+elapsed for x in costs]
        report['cpu'][name]=[elapsed,*costs]
        print(name,[sum(z[k] for z in rows) for k in ('count','local','proof','branched','yes','unknown')],
              costs,flush=True)
    report['wall']=monotonic()-start
    save('columns' if mode==1 else 'clock',report)

if __name__=='__main__':
    with process('scan') as proc:run(proc,{'columns':1,'clock':2}[sys.argv[1]])
