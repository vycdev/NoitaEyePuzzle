"""Global rotations of the allowed columns. Bit positions denote offsets in A,
rows in B. No key search is involved in the local test."""
from collections import Counter,defaultdict
from copy import copy
from functools import lru_cache
from itertools import combinations
from time import process_time,monotonic
import model as M
from model import L,D,B,I,rng
from decision import decide,process


def shift(c,b):
    s=copy(c)
    s.C=[(v+b)%82 for v in c.C]
    s.Cinv={x:j for j,x in enumerate(s.C)}
    s.D=[[s.Cinv.get(row[y],-1) for y in range(82)] for row in s.Qinv]
    return s


def menu(n,C):
    colsets={}
    for i in range(n):
        S=frozenset((v+i)%n for v in C)
        colsets.setdefault(S,[]).append(i)
    reverse=frozenset((-v)%n for v in C)
    return [h[0] for h in colsets.values()],reverse in colsets


def pack(n,C,Q,Qinv):
    # Offset bits by row, computed by subtracting allowed column numbers.
    offsets=tuple(tuple(D.bits((row[y]-c)%n for c in C) for y in range(n)) for row in Qinv)
    # Row bits by offset, computed from the forward permutations.
    blocks=[]
    for b in range(n):
        rowsets=[0]*n
        for r,row in enumerate(Q):
            for col in C:
                rowsets[row[(col+b)%n]]|=1<<r
        blocks.append(rowsets)
    return offsets,blocks


@lru_cache(None)
def tables(cid):
    c=L.Cell(cid)
    return pack(82,c.C,c.Q,c.Qinv)


def mask(group,cap,offsets):
    whole=0
    for row in offsets[:cap]:
        use=row[group[0]]
        for x in group[1:]:
            use &= row[x]
        whole |= use
    return whole


def reference(group,cap,blocks):
    yes=0
    allow=(1<<cap)-1
    for row in reversed(blocks):
        v=allow
        for y in group:
            v &= row[y]
        yes=2*yes+bool(v)
    return yes


def lists(c,wires):
    events=defaultdict(set)
    rev=defaultdict(set)
    for w in wires:
        for i in range(1,len(w)):
            g=w[i-1] if i>1 else c.B[0]
            if g==w[i]:
                assert i==1
                continue
            events[i,g].add(c.B.index(w[i])-int(c.B.index(w[i])>c.B.index(g)))
    for i in range(max(map(len,wires))-1,0,-1):
        for w in reversed(wires):
            if i>=len(w):
                continue
            g=w[i-1] if i>1 else c.B[0]
            if g==w[i]:
                assert i==1
                continue
            deck=list(c.B)
            deck.remove(g)
            rev[i,g].add(deck.index(w[i]))
    assert rev==events
    return sorted((i,g,tuple(sorted(v))) for (i,g),v in events.items())


def local(c,wires,cache):
    offsets,blocks=tables(c.cid)
    events=lists(c,wires)
    reps,reflection=menu(82,c.C)
    assert reflection
    all_mask=D.bits(reps)
    c1bad=any(w[1]==c.B[0] for w in wires)
    remaining=[0 if c1bad else all_mask,all_mask]
    histogram=[Counter(),Counter()]
    if c1bad:
        histogram[0]['forbidden']=len(reps)
    for i,g,ys in events:
        for j,f in enumerate((1,3)):
            if i<f:
                continue
            cap=c.A+int(i==f)
            if (ys,cap) not in cache:
                x=mask(ys,cap,offsets)
                assert x==reference(ys,cap,blocks)
                cache[ys,cap]=x
            hit=cache[ys,cap]
            lost=remaining[j]&~hit
            if lost:
                histogram[j][str(i)]+=bin(lost).count('1')
                remaining[j]&=hit
    for j in (0,1):
        assert len(reps)==sum(histogram[j].values())+bin(remaining[j]).count('1')
    return dict(period=len(reps),reflection=reflection,first=histogram,
                passed=[list(D.members(x)) for x in remaining])


def controls():
    tested=0
    for n in range(3,8):
        random=rng('tiny_offset',n)
        Q=[random.sample(range(n),n) for _ in range(4)]
        inv=[[row.index(i) for i in range(n)] for row in Q]
        for m in range(1,(1<<n)):
            C=list(D.members(m))
            o,t=pack(n,C,Q,inv)
            for s in range(1,1<<n):
                ys=list(D.members(s))
                for cap in (3,4):
                    expected=sum(1<<b for b in range(n) if any(
                        set(ys)<={row[(x+b)%n] for x in C} for row in Q[:cap]))
                    assert mask(ys,cap,o)==reference(ys,cap,t)==expected
                    tested+=1
    full=[]
    for cid in range(48):
        c=L.Cell(cid)
        r=rng('plant_offset',cid)
        b=r.randrange(1,82)
        s=shift(c,b)
        H=[r.randrange(c.A) for _ in range(83)]
        k=[r.randrange(c.A) for _ in range(160)]
        reset=c.A if cid%3 else r.randrange(c.A)
        js=[[r.randrange(c.A) for _ in range(n+1-c.frame)] for n in M.lengths]
        wires=[M.emit(s,[B.C0[p],66,5][:c.frame],seq,reset,H,k) for p,seq in enumerate(js)]
        # For c3 tests c1,c2 are external. For c1 random packet prefixes
        # can start with different letters, still from the same first row.
        info=local(c,wires,{})
        assert b%info['period'] in info['passed'][cid%2]
        ys=[M.SD.y_sd(c.B,w,c.frame)[0] for w in wires]
        M.replay(s,wires,ys,reset,H,k,js)
        R,edges,ev=M.groups(s,wires,ys)
        f,rev=M.forward(s,wires)
        assert f==R and reset in R and edges=={e:D.bits(a) for e,a in rev.items()}
        sol=dict(enumerate(H))
        sol.update({83+t:-x%c.A for t,x in enumerate(k)})
        D.verify(c.A,rev,sol,None)
        full.append([cid,b,info['period']])
    return dict(tiny=tested,plants=full)


def build(cid,b,j,packet,decks):
    s=shift(L.Cell(cid+j,decks),b)
    ys=[M.SD.y_sd(s.B,w,s.frame)[0] for w in packet]
    R,edges,ev=M.groups(s,packet,ys)
    f,reverse=M.forward(s,packet)
    assert R==f and R and all(edges.values()) and edges=={e:D.bits(a) for e,a in reverse.items()}
    body={(g,v+s.frame):x for (g,v),x in edges.items() if v+s.frame>=87}
    rev={(g,v+s.frame):x for (g,v),x in reverse.items() if v+s.frame>=87}
    early=[(g,v) for g,v in edges if v+s.frame<87]
    assert len(early)==len(set(v for g,v in early))
    return s,ys,R,edges,body,rev


def extend(row,wires,answer):
    s,ys,R,edges,body,rev=row
    sol={g:answer.get(g,0) for g in range(83)}
    for (g,v),mask0 in edges.items():
        sol[v]=answer[v+s.frame] if v+s.frame>=87 else (sol[g]-next(D.members(mask0)))%s.A
    M.replay_free(s,wires,ys,min(R),sol)


def scan(p,inputs,budget):
    start=process_time()
    reports={}
    remain=[]
    cache=defaultdict(dict)
    for name,wires,decks in inputs:
        cell={}
        for cid in range(0,48,2):
            c=L.Cell(cid,decks)
            info=local(c,wires,cache[cid])
            cell[cid]=info
            for b in sorted(set().union(*info['passed'])):
                frames=[j for j in range(2) if b in info['passed'][j]]
                remain.append((name,cid,b,frames,wires,decks))
        reports[name]=dict(cells=cell,survivors=[])
    print('local',len(inputs),len(remain),'cpu',process_time()-start,flush=True)
    a=btime=0
    for i,(name,cid,b,frames,wires,decks) in enumerate(remain):
        items=[build(cid,b,j,wires,decks) for j in frames]
        s,ys,R,edges,body,reverse=items[0]
        assert all(x[4:]==items[0][4:] for x in items)
        common=process_time()-start
        left=len(remain)-i
        limits=tuple(max(0,(budget-5-common-used)/left) for used in (a,btime))
        status,sol=decide(p,s.A,body,reverse,limits)
        if sol is not None:
            for x in items:
                extend(x,wires,sol)
        a+=status['a']
        btime+=status['b']
        outcome=dict(ids=[cid+j for j in frames],offset=b,**status)
        reports[name]['survivors'].append(outcome)
        if name=='eyes':
            print(outcome,flush=True)
    common=process_time()-start
    assert common+max(a,btime)<budget
    return dict(common=common,search=a,replay=btime,packets=reports)


if __name__=='__main__':
    M.prepare()
    t,w=process_time(),monotonic()
    report={'practice':controls()}
    print('controls',report['practice']['tiny'],len(report['practice']['plants']),flush=True)
    wires=M.prepare(True)
    cases=list(M.packets(wires))
    with process() as proc:
        for name,xx,budget in [('nulls',cases[:-1],200),('eyes',cases[-1:],400)]:
            report[name]=scan(proc,xx,budget)
            report.update(wall=monotonic()-w,python=process_time()-t)
            M.save('offset',report)
            print(name,{k:v for k,v in report[name].items() if k!='packets'},flush=True)
