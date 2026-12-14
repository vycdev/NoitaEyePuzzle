"""Upper freedom for classifying row rewrites. Support obstruction only."""
from collections import Counter
import csv
from functools import lru_cache
import itertools as it
import random
import time
import trial as t
import scatter

CAP = 1_000_000


def before_change(wire):
    seen=set()
    for i,c in enumerate(wire):
        if c in seen:
            return i+1
        seen.add(c)
    return len(wire)


def preallocated(k,n=83):
    d,rows=t.materials(k.stop)
    pos,dest=scatter.materials(k.stop)
    book=[t.orient(rows[g if k.order=='number' else d.index(g)],k.direction) for g in t.I]
    inv=[dest[g if k.order=='number' else pos[g]] for g in t.I]
    return (d,book),(pos,inv)


def options(k,wire,book):
    seen=Counter()
    result=[]
    table=list(book)
    choices=[[] for _ in book]
    for g in wire:
        q=table[g]
        choices[g].append(q)
        result.append(tuple(choices[g]))
        table[g]=bytes(q[j] for j in q)
        seen[g]+=1
    return result


def gather_test(k,frame,wire,required,limit,material):
    d,book=material
    n=len(d)
    events=options(k,wire,book)
    calls=0
    def visit(i,deck,used):
        nonlocal calls
        if calls==CAP:
            return 'cap'
        calls+=1
        if i==len(wire):
            return 'open'
        r=deck.index(wire[i])
        if r==0 or (len(used)==limit and r not in used):
            return 'reject'
        d=list(deck)
        if k.move=='cut':
            d=d[r:]+d[:r]
        elif k.move=='swap':
            d[r],d[0]=d[0],d[r]
        else:
            d.insert(0,d.pop(r))
        for q in events[i]:
            step=visit(i+1,bytes(d[j] for j in q),used|{r})
            if step!='reject':
                return step
        return 'reject'
    verdict=visit(0,t.init_deck(d,k.init,frame),set(required))
    return verdict,calls


def inverse_test(k,frame,wire,required,limit,material):
    pos,dest=material
    n=len(pos)
    if k.init=='frame':
        pos=bytes(0 if g==frame[-1] else pos[frame[-1]] if x==0 else x
                  for g,x in enumerate(pos))
    masks=[1<<j for j in range(n)]
    root=sum(masks[i] for i in required)
    powers=[wire[:i].count(g)+1 for i,g in enumerate(wire)]
    work=[(0,pos,root,len(required))]
    checked=0
    while work:
        if checked==CAP:
            return 'cap',checked
        i,p,used,count=work.pop()
        checked+=1
        if i==len(wire):
            return 'open',checked
        g=wire[i]
        r=p[g]
        count+=not (used & masks[r])
        if not r or count>limit:
            continue
        if k.move=='swap':
            moved=bytes(r if j==0 else 0 if j==r else j for j in p)
        elif k.move=='extract':
            moved=bytes(0 if j==r else j+int(j<r) for j in p)
        else:
            moved=bytes((j-r)%n for j in p)
        for v in reversed(range(powers[i])):
            step=scatter.powered(dest[g],v,k.direction=='inverse')
            q=moved.translate(step.ljust(256,b'\xff'))
            work.append((i+1,q,used|masks[r],count))
    return 'reject',checked


def both(k,frame,wire,other,req,limit,materials):
    a=gather_test(k,frame,wire,req,limit,materials[0])
    b=inverse_test(k,frame,other,req,limit,materials[1])
    assert a==b
    return a


def keys():
    return [k for k in t.programs() if k.selector=='label' and k.evolve=='static']


def small(rng):
    # Enumerate all exponent words independently on size four, exact widths.
    counts=Counter()
    n=4
    for move in ('swap','extract','cut'):
        k=keys()[0]._replace(move=move,order='number',direction='direct',init='reserved')
        d=bytes(rng.sample(range(n),n))
        rows=[bytes([0]+rng.sample(range(1,n),n-1)) for _ in d]
        materials=((d,rows),(scatter.inverse(d),list(map(scatter.inverse,rows))))
        for word in it.product(range(n),repeat=4):
            choices=[range(word[:i].count(g)+1) for i,g in enumerate(word)]
            best=10
            for powers in it.product(*choices):
                deck=list(d)
                trace=[]
                for g,v in zip(word,powers):
                    r=deck.index(g)
                    if not r:
                        break
                    trace.append(r)
                    if move=='swap':
                        deck[r],deck[0]=deck[0],deck[r]
                    if move=='extract':
                        deck=[deck[r]]+deck[:r]+deck[r+1:]
                    if move=='cut':
                        deck=deck[r:]+deck[:r]
                    for _ in range(2**v):
                        deck=[deck[j] for j in rows[g]]
                else:
                    best=min(best,len(set(trace)))
            for limit in range(1,n):
                s,_=both(k,b'',bytes(word),bytes(word),set(),limit,materials)
                assert s==('reject' if best>limit else 'open')
                counts[s]+=1
    return counts


def plants(rng):
    counts=Counter()
    for k in keys():
        mats=preallocated(k)
        d,book=mats[0]
        frame=bytes([50,66,5][:k.start])
        # Ensure multiple repeats early enough to exhaustively visit them.
        wire=bytes((1,2,1,2,1,3,2,1))
        if wire[0]==t.init_deck(d,k.init,frame)[0]:
            wire=bytes(x+4 for x in wire)
        deck=list(t.init_deck(d,k.init,frame))
        selected=set()
        for g,rows in zip(wire,options(k,wire,book)):
            r=deck.index(g)
            assert r
            selected.add(r)
            if k.move=='swap':
                deck[r],deck[0]=deck[0],deck[r]
            elif k.move=='extract':
                deck.insert(0,deck.pop(r))
            else:
                deck=deck[r:]+deck[:r]
            row=rng.choice(rows)
            deck=[deck[j] for j in row]
        assert both(k,frame,wire,wire,selected,len(selected),mats)[0]=='open'
        counts['short_variable']+=1
        # A long sparse plant with an arbitrary permanent refresh. Only the
        # mandatory prefix is constrained, so no search over these rows.
        sites=rng.sample(range(1,83),37)
        ranks=bytes(rng.choices(sites,k=112))
        deck=list(t.init_deck(d,k.init,frame))
        rows=book.copy()
        long=bytearray()
        for r in ranks:
            g=deck[r];long.append(g)
            if k.move=='swap':
                deck[r],deck[0]=deck[0],deck[r]
            elif k.move=='extract':
                deck.insert(0,deck.pop(r))
            else:
                deck=deck[r:]+deck[:r]
            deck=[deck[j] for j in rows[g]]
            rows[g]=bytes([0]+rng.sample(range(1,83),82))
        end=before_change(long)
        assert t.physical(k,frame,long[:end],False)[0]==ranks[:end]
        counts['arbitrary_refresh']+=1
    return counts


def run():
    start=time.monotonic()
    rng=random.Random(693)
    checks=small(rng)
    checks.update(plants(rng))
    print(checks,flush=True)
    mid=time.monotonic()
    packet,other,_=t.packet()
    rows=[]
    counts=Counter()
    for k in keys():
        mandatory=set()
        lengths=[]
        for w,v in zip(packet,other):
            prefix=w[:k.start]
            wire=w[k.start:]
            size=before_change(wire)
            assert len(set(wire[:size-1]))==size-1 and wire[size-1] in wire[:size-1]
            lengths.append(size)
            paths=[]
            for rule in ('static','square'):
                h=k._replace(evolve=rule)
                a=t.physical(h,prefix,wire,False)[0]
                b=scatter.stream(h,v[:k.start],v[k.start:],False)[0]
                assert a==b and len(a)==len(wire)
                paths.append(a[:size])
            assert paths[0]==paths[1]
            mandatory.update(paths[0])
        assert len(set(lengths))>=1
        counts['arbitrary37']+=len(mandatory)>37
        for n in (27,30):
            counts['literal'+str(n)]+=max(mandatory)>n
        record=[k.tag(),len(mandatory),max(mandatory)]
        if len(mandatory)<=37:
            mats=preallocated(k)
            results=[]
            for w,v in zip(packet,other):
                status,calls=both(k,w[:k.start],w[k.start:],v[k.start:],mandatory,37,mats)
                record.extend([status,calls])
                counts[status]+=1
                counts['nodes']+=calls
                results.append(status)
            counts['powers37']+='reject' in results
        rows.append(record)
    with (t.OUT/'prefix.csv').open('w',newline='') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['program','mandatory_width','largest_rank']+
                        [x+suffix for x in t.NAMES for suffix in ('_status','_nodes')])
        writer.writerows(rows)
    result=dict(checks=checks,counts=counts,seconds=dict(checks=mid-start,eyes=time.monotonic()-mid))
    print(result)
    t.save('prefix.json',result)


if __name__=='__main__':
    run()
