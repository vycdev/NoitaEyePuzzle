"""Exact same-book policy collisions over the supplied-source distribution."""
from collections import Counter
import itertools
import time

from inputs806 import I, STATES, STAGES, source, save, rng
from practice import layouts

LENS = (20,24,40,64)


def rounded(seed,m):
    table = []
    for _ in range(64):
        seed = 16807*seed%2147483647
        table.append([((k-1)*seed+1073741823)//2147483647 for k in range(m+1)])
    return table


def classify(sizes,t,deleted,table):
    one = later = diff = len(t)
    earlier = t[0] if deleted else -1
    consumed = 0
    for i,x in enumerate(t):
        k = sizes[x]-(x==earlier)
        earlier=x
        if not k:
            return None
        if k==1:
            one=min(one,i)
        else:
            if one<i:
                later=min(later,i)
            if table[i][k]!=table[consumed][k]:
                diff=min(diff,i)
            consumed+=1
    return one,later,diff


def physical(pools,t,g,s):
    """Stop comparing at first difference but continue measuring legality."""
    a,b = s,s
    one = later = diff = len(t)
    for i,x in enumerate(t):
        pool = pools[x].copy()
        if g in pool:
            pool.remove(g)
        if not pool:
            return None
        if len(pool)==1:
            if one==len(t):
                one=i
        elif one<i and later==len(t):
            later=i
        if diff==len(t):
            if len(pool)!=1:
                a=I.step(a)
            b=I.step(b)
            g=pool[I.draw(len(pool),a)]
            if g!=pool[I.draw(len(pool),b)]:
                diff=i
        else:
            # From now on only the preceding letter's membership matters.
            g=pool[-1]
    return one,later,diff


def counts(values,weights,n):
    # weights indexed by proposed retained owner, shared by both resets
    out=Counter()
    for x,w in weights:
        sides=[]
        for length in n:
            c=values[x,length]
            sides.append(c)
        for key in ('legal','quiet','tail','equal'):
            out[key]+=w*sides[0][key]*sides[1][key]
    assert out['quiet']<=out['tail']<=out['equal']<=out['legal']
    return out


def checks():
    n=0
    for m in ((1,2,2),(1,2,3)):
        for s in STATES.values():
            table=rounded(s,max(m))
            for book in layouts(m):
                pools=[[j for j,y in enumerate(book) if y==x] for x in range(len(m))]
                for t in itertools.product(range(len(m)),repeat=4):
                    for g in (-1,0,3):
                        expected=classify(m,t,g>=0 and book[g]==t[0],table)
                        assert physical(pools,t,g,s)==expected
                        n+=1
    return n


def main():
    before=time.process_time()
    tiny=checks()
    data,starts,sizes,_=source()
    freq=Counter(data[i:i+64] for i in starts)
    result=[]
    calls=Counter()
    for label,s in STATES.items():
        table=rounded(s,max(sizes))
        deck=[x for x,m in enumerate(sizes) for _ in range(m)]
        r=rng('invisible/'+label)
        r.shuffle(deck)
        pools=[[i for i,y in enumerate(deck) if y==x] for x in range(len(sizes))]
        parts={(x,deleted,k):Counter() for x in range(30) for deleted in (0,1) for k in LENS}
        for t,amount in freq.items():
            for deleted in (0,1):
                g=r.choice(pools[t[0]]) if deleted else -1
                outcome=classify(sizes,t,deleted,table)
                assert physical(pools,t,g,s)==outcome
                calls[label]+=1
                if outcome is None:
                    continue
                one,later,diff=outcome
                for length in LENS:
                    c=parts[t[0],deleted,length]
                    c['legal']+=amount
                    c['quiet']+=amount*(one>=length)
                    c['tail']+=amount*(later>=length)
                    c['equal']+=amount*(diff>=length)
        by={}
        for h in range(-1,30):
            for length in LENS:
                by[h,length]=sum((parts[x,h==x,length] for x in range(30)),Counter())
        print(label,calls,flush=True)
        for frame in (1,3):
            weights=[(-1,1)] if frame==1 else list(enumerate(sizes))
            out=[counts(by,weights,n) for n in STAGES]
            assert len({c['legal'] for c in out})==1
            result.append(dict(deck=label,frame=frame,stages=out))
            print(frame,[(round(c['equal']/c['legal'],6),round(c['quiet']/c['legal'],6)) for c in out],flush=True)
    save('invisible.json',dict(tiny=tiny,comparisons=calls,cells=result,cpu=time.process_time()-before))


if __name__=='__main__':
    main()
