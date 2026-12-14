"""Constructive lower bound on identification length across source samplers."""
import itertools
import random
import time
from ambiguity import limits,candidates,backwards,ALL
from replay import P,A,ii,pick,checked,save
from census import cut


def overlaps(i,x,y,d):
    # No wrap can share a bin: even across rules, maximum span < p/2.
    for j in range(i+1):
        l=max(cut(i,j,x),cut(i,j,y)-d)
        r=min(cut(i,j+1,x),cut(i,j+1,y)-d)
        if l<r:
            return True
    return False


def verify(seed,rules,k):
    pool=list(range(83))
    state=seed
    seq=[]
    for rule in rules:
        state=ii.advance(state)
        idx=ii.pick(state,len(pool)-1,rule)
        seq.append(pool[idx])
        pool[idx]=pool[-1]
        pool.pop()
    if len(set(rules))==1:
        assert checked(seed,83,k,rules[0])['deck'][-k:]==seq[::-1]
    return seq


def witness(d,k,rng):
    choices=[]
    for t in range(k):
        delta=((pow(A,t,P)*d+P//2)%P)-P//2
        ok={(a,b) for a,b in itertools.product(ALL,repeat=2) if overlaps(82-t,a,b,delta)}
        choices.append(ok)
    fixed=sorted(set.intersection(*choices))
    row=dict(d=d,fixed=fixed,possible_mixed=all(choices))
    if not all(choices):
        return row
    if not fixed:
        choices=list(map(sorted,choices))
    for trial in range(1,1000001):
        x=rng.randrange(1,P-d)
        u,v=x,x+d
        legal=fixed
        path=[]
        for t in range(k):
            # Fixed laws once chosen must remain feasible through the entire deal.
            legal=[(a,b) for a,b in (legal if fixed else choices[t])
                     if pick(u,82-t,a)==pick(v,82-t,b)]
            if not legal:
                break
            path.append(legal[0])
            u,v=u*A%P,v*A%P
        else:
            if fixed:
                path=[legal[0]]*k
            a,b=zip(*path)
            l,r=ii.reverse(x),ii.reverse(x+d)
            cards=verify(l,a,k)
            assert l!=r and verify(r,b,k)==cards
            row.update(trials=trial,first=[l,a],second=[r,b],dealt=cards)
            return row
    row['cap']=True
    return row


if __name__=='__main__':
    a=time.monotonic()
    cap=[r['spread'] for r in limits()]
    rng=random.Random(688)
    for k in (6,5):
        ds=candidates(P,A,cap[:k])
        assert ds==backwards(P,A,cap[:k])
        rows=[]
        for d in ds:
            row=witness(d,k,rng)
            rows.append(row)
            print(row,flush=True)
            if 'dealt' in row and row['fixed']:
                break
        if any('dealt' in row or 'cap' in row for row in rows):
            break
    save('sharp.json',dict(k=k,possible=ds,rows=rows,elapsed_s=time.monotonic()-a))
