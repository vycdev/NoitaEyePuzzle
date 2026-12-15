"""Practice controls. No Eye strings needed."""
from collections import Counter
import statistics
import time
from core import *


def tiny():
    rand=rng('tiny')
    checks=Counter()
    for lens,a in [([1,1,1],2),([2,2],2),([4],2),([3,1],3),([4,2],2),([6],3),([3,2],2),([2,3,1],2)]:
        n=sum(lens)
        b=bytes(rand.sample(range(n),n))
        order=rand.sample(range(n),n)
        s=[None]*n
        for length in lens:
            c=order[:length]
            order=order[length:]
            for r,t in zip(c,c[1:]+c[:1]):
                s[r]=t
        m=Rings(b,bytes(s))
        texts=(bytes([0,1,0]),bytes([1,1]))
        ranks={}
        # Physical deck, repeated single steps, no use of cycle coordinates.
        for r in itertools.permutations(range(n),a):
            for d in itertools.product(range(m.order),repeat=a):
                valid=True
                for j,k in zip(r,d):
                    for _ in range(k):
                        j=s.index(j)
                    valid &= j not in r
                wires=[]
                for text in texts:
                    deck=b
                    w=[]
                    for x in text:
                        w.append(deck[r[x]])
                        for _ in range(d[x]):
                            deck=bytes(deck[t] for t in s)
                    assert bytes(w)==physical(m,text,(r,d),valid)==m.emit(text,(r,d))
                    wires.append(bytes(w))
                key=tuple(wires)
                ranks[key]=ranks.get(key,False) or valid
                checks['keys']+=1
                checks['legal']+=valid
        # All possible observed pairs, including illegal emissions.
        for w in itertools.product(range(n),repeat=5):
            pair=bytes(w[:3]),bytes(w[3:])
            status=decide(m,a,texts,pair)
            assert (status=='safe')==ranks.get(pair,False)
            assert (status in ('safe','safety'))==(pair in ranks)
            assert (joint(m,a,texts,pair)==0)==(status not in ('cycle','linear'))
            checks[status]+=1
    # Incompatible steps on lengths 4 and 6, even though each excerpt fits alone.
    # B=identity. x emits on the 4-ring at 0,1,2. On the 6-ring, y advances
    # by 1. Its last two emissions would be two apart with x=1. Use three.
    m=Rings(bytes(range(10)),bytes([1,2,3,0,5,6,7,8,9,4]))
    ts=(bytes([0,0,0]),bytes([1,1,0,1]))
    # x at t=2 in second text fixes d(y) mod 4. Set y=1 and r(x)=0.
    ws=(bytes([0,1,2]),bytes([4,5,2,8]))
    assert all(decide(m,2,[t],[w])=='safe' for t,w in zip(ts,ws))
    assert decide(m,2,ts,ws)=='linear' and joint(m,2,ts,ws)==2*2
    assert decide(m,2,ts,(ws[0],bytes([4,5,2,7])))=='safe'
    # Equal reset starts, exact duplicates, offsets counted separately.
    t=bytes([0,1,1,0])
    w=m.emit(t,([0,4],[1,1]))
    lists=([0,4],[0,4])
    assert joins(m,2,t+t,(w,w),lists,4,4)['safe']==4
    try:
        joins(m,2,t+t,(w,w),lists,4,3)
        assert False
    except Cap:
        pass
    return checks


def compare():
    rand=rng('mixed')
    stats=Counter()
    for rep in range(4000):
        n=rand.randint(2,32)
        a=rand.randint(1,min(9,n))
        m=Rings(bytes(rand.sample(range(n),n)),bytes(rand.sample(range(n),n)))
        key=rand.sample(range(n),a),[rand.randrange(m.order) for _ in range(a)]
        texts=[bytes(rand.choices(range(a),k=rand.randint(2,40))) for _ in range(2)]
        wires=[m.emit(t,key) for t in texts]
        if rep%3:
            j=rand.randrange(2)
            v=bytearray(wires[j]); i=rand.randrange(len(v))
            c=m.c[m.pos[v[i]][0]]
            v[i]=rand.randrange(n) if rep%3==1 else m.b[rand.choice(c)]
            wires[j]=bytes(v)
        status=equations(m,a,texts,wires)[0]
        if not rep%3:
            assert status=='ok'
        assert (status=='ok')==(joint(m,a,texts,wires)==0)
        stats[status]+=1
        for t,w in zip(texts,wires):
            ok=equations(m,a,[t],[w])[0]=='ok'
            for route in [0,1]:
                assert (local(route,m,a,w,t,[0],len(t))[0]==0)==ok
    return stats


def full():
    rows=[]
    for a,(book,starts,_) in books().items():
        rand=rng(('full',a))
        for i in range(24):
            name,b,s=list(menu())[i%3]
            m=Rings(b,s)
            # Every case has a repeated letter and still has unused readers.
            while True:
                ts=tuple(book[o:o+64] for o in rand.sample(starts,2))
                if len(set(b''.join(ts)))<a:
                    break
            key=m.draw(rand,a)
            ws=tuple(physical(m,t,key) for t in ts)
            assert ws==tuple(m.emit(t,key) for t in ts)
            for t,w,L in zip(ts,ws,[24,20]):
                for route in (0,1):
                    for length in [L,40,64]:
                        assert local(route,m,a,w,t,[0],length)==[0]
            assert decide(m,a,ts,ws)=='safe' and not joint(m,a,ts,ws)
            # A different second table, with identical first reader. Search
            # for a contradiction that needs both excerpts and has no cycle conflict.
            for attempt in range(100):
                r,d=key
                d2=d.copy()
                x=rand.choice(ts[1][:-1])
                k=rand.randrange(m.order)
                if power(s,k).index(r[x]) in r:
                    continue
                d2[x]=k
                bad=ws[0],physical(m,ts[1],(r,d2))
                z=joint(m,a,ts,bad)
                if z>0:
                    assert decide(m,a,ts,bad)=='linear'
                    assert equations(m,a,[ts[1]],[bad[1]])[0]=='ok'
                    break
            else:
                raise AssertionError('no conflicting step')
            rows.append([a,name,a-len(set(b''.join(ts))),z])
    return rows


def forks():
    rows=[]
    for a,(book,_,_) in books().items():
        settings=[Rings(b,s) for name,b,s in menu()]
        for k in range(1,5):
            rand=rng(('edit',a,k))
            dist=Counter()
            equal_phase=early=0
            by_stop=[Counter() for _ in settings]
            for i in range(2000):
                m=settings[i%3]
                ts=edits.make_pair(rand,book,k)
                key=m.draw(rand,a)
                u,v=[m.emit(t,key) for t in ts]
                assert u[:20]==v[:20] and u[20]!=v[20]
                assert not edits.has_double(u) and not edits.has_double(v)
                z=edits.xq([x!=y for x,y in zip(u[20:],v[20:])],4) or 41
                h=sum(key[1][x]-key[1][y] for x,y in zip(ts[0][20:20+k],ts[1][20:20+k]))
                if h%m.order==0:
                    assert z<=k
                    equal_phase+=1
                # Independent check by exact cycle returns over the common suffix.
                for j in range(20+k,80):
                    r=key[0][ts[0][j]]
                    c=m.pos[m.b[r]][0]
                    assert (u[j]==v[j])==(h%m.sizes[c]==0)
                if i<9:
                    assert [physical(m,t,key) for t in ts]==[u,v]
                dist[z]+=1
                early+=z<=4
                by_stop[i%3][z]+=1
            rows.append(dict(a=a,k=k,median41=statistics.median(dist.elements()),
                             by4=early,equal_phase=equal_phase,hist=dist,stops=by_stop))
    return rows


if __name__=='__main__':
    data={}
    for fn in [tiny,compare,full,forks]:
        cpu=time.process_time()
        value=fn()
        data[fn.__name__]=dict(cpu=time.process_time()-cpu,value=value)
        print(fn.__name__,data[fn.__name__]['cpu'],value if fn in (tiny,compare) else len(value),flush=True)
    save('practice.json',data)
