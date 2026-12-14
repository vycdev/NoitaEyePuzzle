"""A prefix obstruction for all fixed update exponents. No exponent output."""
from collections import Counter
import csv
from functools import lru_cache
import itertools as it
import math
import random
import time
import powers as p
import trial as t
import scatter

CAP=2000000


def compose(outer,inner):
    return inner.translate(outer.ljust(256,b'\xff'))


@lru_cache(maxsize=16384)
def multiply(q,e):
    if e==0:
        return bytes(range(len(q)))
    if e==1:
        return q
    a=multiply(q,e//2)
    a=compose(a,a)
    return compose(q,a) if e%2 else a


@lru_cache(maxsize=16384)
def jump(row,k,v):
    # Directly exponentiate k on each individual cycle, not on the full row.
    dest=[None]*len(row)
    for x in range(len(row)):
        if dest[x] is not None:
            continue
        cycle=[x]
        while row[cycle[-1]]!=x:
            cycle.append(row[cycle[-1]])
        delta=pow(k,v,len(cycle))
        for j,g in enumerate(cycle):
            dest[g]=cycle[(j+delta)%len(cycle)]
    return bytes(dest)


@lru_cache(None)
def order(row):
    seen=set()
    n=1
    for x in range(len(row)):
        if x not in seen:
            j=x
            length=0
            while j not in seen:
                seen.add(j)
                j=row[j]
                length+=1
            n=n*length//math.gcd(n,length)
    return n


@lru_cache(None)
def shift(n,move,r):
    if move=='swap':
        return bytes(r if x==0 else 0 if x==r else x for x in range(n))
    if move=='extract':
        return bytes(0 if x==r else x+int(x<r) for x in range(n))
    return bytes((x+n-r)%n for x in range(n))


def interval(state,events,used,move,rows,scatter_mode,limit):
    n=len(state)
    for i,g in enumerate(events):
        r=state[g] if scatter_mode else state.index(g)
        used=used|{r}
        if r==0 or len(used)>limit:
            return None
        if scatter_mode:
            state=compose(shift(n,move,r),state)
            if i+1<len(events):
                state=compose(rows[g],state)
        else:
            if move=='cut':
                state=state[r:]+state[:r]
            elif move=='swap':
                state=bytes([g])+state[1:r]+state[:1]+state[r+1:]
            else:
                state=bytes([g])+state[:r]+state[r+1:]
            if i+1<len(events):
                state=compose(state,rows[g])
    return state,used


def test(data,move,rows,limit,scatter_mode):
    # A segment starts *after* raising the repeated card to the top, and ends
    # after moving the next repeat there but before applying its action.
    used=frozenset()
    states=[]
    chains=[]
    for state,wire in data:
        if scatter_mode:
            seen=Counter()
            repeats=[]
            for j,g in enumerate(wire):
                if seen[g]:
                    repeats.append((j,seen[g]))
                seen[g]+=1
        else:
            repeats=[(j,wire[:j].count(g)) for j,g in enumerate(wire) if g in wire[:j]]
        end=repeats[0][0]+1 if repeats else len(wire)
        nxt=interval(state,wire[:end],used,move,rows,scatter_mode,limit)
        if nxt is None:
            return 'reject',0,0
        state,used=nxt
        states.append(state)
        chain=[]
        for j,(at,v) in enumerate(repeats[:6]):
            row=rows[wire[at]]
            end=repeats[j+1][0]+1 if j+1<len(repeats) else len(wire)
            if at+1<end:
                chain.append((row,v,order(row),wire[at+1:end]))
        chains.append(chain)
    cursors=[0]*len(chains)
    schedule=[]
    m=1
    while True:
        tasks=[]
        for i,chain in enumerate(chains):
            if cursors[i]<len(chain):
                row,v,n,events=chain[cursors[i]]
                tasks.append((n//math.gcd(n,m),-len(events),i))
        if not tasks:
            break
        factor,_,i=min(tasks)
        q,v,n,events=chains[i][cursors[i]]
        if not scatter_mode:
            assert n==p.period(q)
        schedule.append((i,m,factor,q,v,n,events))
        m*=factor
        cursors[i]+=1
    count=0
    depth=0
    def prove(j,h,mask):
        nonlocal count,depth
        if j==len(schedule):
            return 'open'
        i,m,factor,q,v,n,events=schedule[j]
        prev=states[i]
        depth=max(j+1,depth)
        for t0 in range(factor):
            if count==CAP:
                return 'cap'
            count+=1
            residue=h+t0*m
            if scatter_mode:
                state=compose(jump(q,residue%n,v),prev)
            else:
                state=compose(prev,multiply(q,pow(residue,v,n)))
            nxt=interval(state,events,mask,move,rows,scatter_mode,limit)
            if nxt is not None:
                states[i],new=nxt
                status=prove(j+1,residue,new)
                states[i]=prev
                if status!='reject':
                    return status
        return 'reject'
    return prove(0,0,used),count,depth


def exercise(data,move,rows,limit):
    inverse=list(map(scatter.inverse,rows))
    a=test(data,move,rows,limit,False)
    b=test([(scatter.inverse(d),w) for d,w in data],move,inverse,limit,True)
    assert a==b
    return a


def literal(wire,d,move,rows,k,encrypt):
    # Direct re-shuffling control. Apply the full updated array on each use.
    deck=list(d)
    current=[list(q) for q in rows]
    out=[]
    for event in wire:
        r=event if encrypt else deck.index(event)
        if not r:
            return None
        g=deck[r]
        out.append(g if encrypt else r)
        if move=='swap':
            deck[0],deck[r]=deck[r],deck[0]
        if move=='extract':
            deck.insert(0,deck.pop(r))
        if move=='cut':
            deck=deck[r:]+deck[:r]
        deck=[deck[j] for j in current[g]]
        perm=current[g] if k>=0 else scatter.inverse(current[g])
        result=list(range(len(d)))
        for _ in range(abs(k)):
            result=[perm[x] for x in result]
        current[g]=result
    return bytes(out)


def synthetic(rng):
    totals=Counter()
    for mv in p.MOVES:
        n=5
        for _ in range(120):
            bank=[bytes([0]+rng.sample(range(1,n),n-1)) for _ in range(n)]
            cycle=math.lcm(*map(order,bank))
            data=[]
            for _ in range(2):
                d=bytes(rng.sample(range(n),n))
                w=[rng.choice(d[1:])]
                for _ in range(7):
                    w.append(rng.choice([x for x in d if x!=w[-1]]))
                data.append((d,bytes(w)))
            minimum=min(len(set(b''.join(literal(w,d,mv,bank,k,False) for d,w in data)))
                        for k in range(-cycle,cycle))
            for limit in (minimum-1,minimum):
                status=exercise(data,mv,bank,limit)[0]
                assert status==('reject' if limit<minimum else 'open')
                totals['small_'+status]+=1
        for e in (-2,-1,0,1,2,3):
            bank=[bytes([0]+rng.sample(range(1,83),82)) for _ in t.I]
            sites=rng.sample(range(1,83),37)
            data=[]
            # Repeated use of a small subset of visible cards with a supplied
            # sparse reader alphabet. No exponent has to be recovered.
            for _ in range(3):
                d=bytes(rng.sample(range(83),83))
                pt=bytes(rng.choices(sites,k=32))
                w=literal(pt,d,mv,bank,e,True)
                assert literal(w,d,mv,bank,e,False)==pt
                data.append((d,w))
            # Directly verify every supplied action in both representations
            # even if a different residue survives the prefix checker first.
            for d,w in data:
                history=Counter()
                deck=d
                pos=scatter.inverse(d)
                for g in w:
                    r=deck.index(g)
                    assert r==pos[g]
                    deck,_=interval(deck,[g],set(),mv,bank,False,82)
                    pos=compose(shift(83,mv,r),pos)
                    row=bank[g]
                    v=history[g]
                    deck=compose(deck,multiply(row,pow(e,v,order(row))))
                    pos=compose(jump(scatter.inverse(row),e,v),pos)
                    assert deck==scatter.inverse(pos)
                    history[g]+=1
            totals['supplied_packets']+=1
    return totals


def run():
    before=time.monotonic()
    checks=synthetic(random.Random(693))
    print(checks,flush=True)
    mid=time.monotonic()
    with (t.OUT/'powers.csv').open() as f:
        rows=list(csv.DictReader(f))
    remaining={r['program'] for r in rows}-{r['program'] for r in rows if int(r['compatible'])==0}
    assert len(remaining)==37
    a,b,_=t.packet()
    results=[]
    counts=Counter()
    for k in p.p.keys():
        if k.tag() not in remaining:
            continue
        (d,rows),(pos,inv)=p.p.preallocated(k)
        inputs=[(t.init_deck(d,k.init,w[:k.start]),w[k.start:]) for w in a]
        negative=[]
        for w in b:
            initial=pos
            if k.init=='frame':
                initial=compose(shift(83,'swap',pos[w[k.start-1]]),pos)
            negative.append((initial,w[k.start:]))
        dest=[scatter.powered(q,0,k.direction=='inverse') for q in inv]
        x=test(inputs,k.move,rows,37,False)
        y=test(negative,k.move,dest,37,True)
        assert x==y
        status,n,depth=x
        counts[status]+=1
        counts['classes']+=n
        results.append([k.tag(),*x])
        print(k.tag(),x,flush=True)
    assert len(results)==37
    with (t.OUT/'common.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['program','status','classes','segments'])
        writer.writerows(results)
    result=dict(checks=checks,counts=counts,seconds=dict(checks=mid-before,eyes=time.monotonic()-mid))
    print(result)
    t.save('common.json',result)


if __name__=='__main__':
    run()
