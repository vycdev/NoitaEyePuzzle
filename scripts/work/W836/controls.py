"""Finite tests, joint contradictions and long-gap first-use controls."""
import sys
from itertools import product, permutations
from types import SimpleNamespace
from time import process_time
from common import (IDS, ROUTES, L, base, old, prepare, save, rng, clock, check, fmt, cuts, invoke,
                    practice, tiny, relax, read, GEN)
from edits import emit


def finite():
    B=list(range(4))
    for rows in product(list(permutations(range(3),2)),repeat=3):
        D=[[r.index(i) if i in r else -1 for i in range(3)] for r in rows]
        c=SimpleNamespace(A=2,B=B,D=D,tape=[0,1,1,0],frame=0)
        for y in product(range(3),repeat=4):
            for rule in (0,1):
                yield 'tables',c,[y],rule,[],-1
    c=SimpleNamespace(A=2,B=B,D=[[0,1,-1],[-1,0,1],[1,-1,0]],tape=[0,1,0,1,1],frame=0)
    for y in product(range(3),repeat=10):
        for rule in (0,1):
            yield 'pairs',c,[y[:5],y[5:]],rule,[],-1
    r=rng('mixed')
    for i in range(3000):
        a=3+i%3
        n=r.randrange(a+1,2*a+2)
        c=SimpleNamespace(A=a,B=r.sample(range(n+1),n+1),frame=0,
                          D=[r.sample(list(range(a))+[-1]*(n-a),n) for j in range(a+1)],
                          tape=r.choices(range(a),k=18))
        y=r.choices(range(n),k=r.randint(1,16))
        ys=[y]
        for j in range(r.randrange(6)):
            m=r.randint(0,len(y))
            ys.append(y[:m]+r.choices(range(n),k=r.randint(int(m==0),18-m)))
        m=r.randrange(a+1) if i%3 else 0
        pre=list(zip(r.sample(range(a),m),r.sample(range(a),m)))
        yield 'mixed',c,ys,i%2,pre,r.randrange(a+1) if i%5==1 else -1


def tiny_tests():
    t0=process_time()
    out=dict(cpu=dict.fromkeys(ROUTES,0),start=clock())
    batch,truth=[],[]
    def run():
        for route in ROUTES:
            for (rec,wit),(c,ys,ks,n,pre,first) in zip(invoke(route,batch),truth):
                assert rec['status']==('YES' if n else 'NO'),(rec,n,c,ys,ks,pre,first)
                if wit:
                    assert (first<0 or wit[0]==first) and all(wit[x+1]==u for x,u in pre)
                    check(c,None,ys,ks,wit)
                out['cpu'][route]+=rec['sec']
        batch.clear()
        truth.clear()
    for i,(name,c,ys,rule,pre,first) in enumerate(finite()):
        ks=[cuts(c,tiny.body(y,c.B),rule) for y in ys]
        n=sum(relax.feasible(c,ys,ks,b,pi) for pi in permutations(range(c.A))
              if all(pi[x]==u for x,u in pre) for b in ([first] if first>=0 else range(c.A+1)))
        packet=fmt('t'+str(i),c,ys,ks,pre)
        batch.append((packet,.5,first))
        truth.append((c,ys,ks,n,pre,first))
        s=out.setdefault(name,dict(total=0,yes=0,unique=0,release=0,freefork=0))
        s['total']+=1
        s['yes']+=int(n>0)
        s['unique']+=int(n==1)
        s['release']+=int(any(c.A in k for k in ks))
        s['freefork']+=int(any(k[t]==c.A and y[:t]==v[:t] and y[t]!=v[t]
                              for y,k in zip(ys,ks) for v in ys for t in range(min(len(y),len(v)))))
        if len(batch)==2000:
            run()
    if batch:
        run()
    for route in ROUTES:
        assert invoke(route,[(packet,0,-1)])[0][0]['status']=='CAP'
    out.update(end=clock(),python=process_time()-t0,zero=True)
    save('tiny',out)
    print(out)


def plants():
    book=base.book('FI30')
    for cid in IDS:
        c=old.cell(cid)
        for i in range(4):
            rule=i%2
            r=rng('plant',cid,i)
            pi=r.sample(range(30),30)
            first=[30,0,r.randrange(1,30),30][i]
            for attempt in range(1,1001):
                js=practice.patterns(c,r,book)
                rows={}
                pairs=[emit(c,[base.C0[p],66,5][:c.frame],first,pi,rule,j,rows,r)
                       for p,j in enumerate(js)]
                w=[z for z,b in pairs]
                ks=[cuts(c,z,rule) for z in w]
                forks=[(p,h-c.frame) for p,h in [(0,3),(3,6),(4,10),(6,21),(0,25)]]
                released=[t+c.frame for p,t in forks if ks[p][t]==30]
                if released:
                    break
            assert released
            ys=[L.trace(c,v) for v in w]
            ok,ev=old.eyes.split_check_table(c,ys)
            assert ok and [e['t']+c.frame for e in ev if e['nvals']>1]==[3,6,10,21,25]
            shared={}
            reset=set()
            new_after_other=set()
            gaps=[]
            for (z,rr),k,y,seq in zip(pairs,ks,ys,js):
                assert old.sd.enc_sd(c.B,y,c.frame,z[:c.frame])==z
                assert [c.D[b][v] for b,v in zip(rr,y)]==seq
                last={}
                for t,b in enumerate(rr):
                    assert shared.setdefault(tuple(z[c.frame:c.frame+t]),b)==b
                    if t==0:
                        assert b==first
                        continue
                    g=z[c.frame+t-1]
                    if g in last:
                        assert k[t]==30 and b<30
                        gaps.append(t-last[g])
                    else:
                        assert k[t]==rule*c.tape[t] and b==(pi[seq[t-1]]+k[t])%30
                        if g in reset:
                            new_after_other.add(g)
                    last[g]=t
                reset.update(last)
            check(c,w,ys,ks,[first]+pi)
            assert max(gaps)>=70 and new_after_other
            stats=dict(attempt=attempt,releases=len(gaps),late=sum(g>=70 for g in gaps),
                       maxgap=max(gaps),forks=released,resets=len(new_after_other))
            yield f'p{cid}_{i}',c,w,ys,ks,first,pi,stats


def full_tests():
    t0=process_time()
    start=clock()
    details={}
    batch=[]
    def add(tag,c,w,ys,ks,ok,pre=(),a=-1,limit=1):
        batch.append(((fmt(tag,c,ys,ks,pre),limit,a),c,w,ys,ks,ok,pre))
    for tag,c,w,ys,ks,first,pi,stats in plants():
        details[tag]=stats
        add(tag+'_true',c,w,ys,ks,True,list(enumerate(pi)),first)
        pre=[(x,pi[x]) for x in rng('partial',tag).sample(range(30),20)]
        add(tag+'_part',c,w,ys,ks,True,pre)
        n=27-c.frame
        add(tag+'_reduced',c,[v[:27] for v in w],[y[:n] for y in ys],[k[:n] for k in ks],True,
            [(x,pi[x]) for x in rng('partial',tag).sample(range(30),15)])
        n=12-c.frame
        add(tag+'_short',c,[v[:12] for v in w],[y[:n] for y in ys],[k[:n] for k in ks],True)
    for tag,c,rule,w,ys,ok in practice.joins():
        if rule not in ('OV','O+'):
            continue
        ks=[cuts(c,z,int(rule=='O+')) for z in w]
        add(tag+('_half' if ok else '_join'),c,w,ys,ks,ok)
    out=dict(start=start,plants=details)
    for route in ROUTES:
        results=[]
        for (rec,wit),((_,_,a),c,w,ys,ks,ok,pre) in zip(invoke(route,[x[0] for x in batch]),batch):
            assert rec['status']==('YES' if ok else 'NO'),rec
            if wit:
                assert (a<0 or wit[0]==a) and all(wit[x+1]==u for x,u in pre)
                check(c,w,ys,ks,wit)
            results.append(rec)
        out[route]=results
        print(route,len(results),sum(r['sec'] for r in results),max(r['branches'] for r in results))
    out.update(end=clock(),python=process_time()-t0)
    save('practice',out)


if __name__=='__main__':
    prepare()
    if sys.argv[1]=='tiny':
        tiny_tests()
    elif sys.argv[1]=='practice':
        full_tests()
    elif sys.argv[1]=='dev':
        for tag,c,w,ys,ks,first,pi,stats in plants():
            if tag in ('p6_0','p6_1','p39_0','p22_1','p46_2'):
                print(tag,stats)
                (GEN/tag).write_text('2 -1 '+fmt(tag,c,ys,ks))
