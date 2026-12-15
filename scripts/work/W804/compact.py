"""Smallest proof by transitions under independent rows at each (g,c)."""
from functools import lru_cache
from itertools import combinations
from collections import defaultdict, Counter
from time import process_time,monotonic
import model as M
import offset as O
from model import L,D,I,B


def all_subsets(items):
    for n in range(1,len(items)+1):
        yield from combinations(items,n)


def cheapest(universe,groups):
    # DP over groups. Keep the cheapest proof reaching each subset of
    # table settings. Because a failed intersection stays empty after
    # more observations, never need two selections from one group.
    states={0:()}
    for menu in groups:
        new=states.copy()
        for mask,chosen in states.items():
            for cover,events in menu.items():
                target=mask|cover
                if target not in new or len(new[target])>len(chosen)+len(events):
                    new[target]=chosen+events
        states=new
    return states.get(universe),len(states)


def independent(universe,groups):
    # Branch on the least frequent uncovered table. If two choices
    # refer to the same group, charge both in full. An optimum needs
    # at most one, since replacing both by their union is no dearer.
    options=defaultdict(list)
    for menu in groups:
        for cover,events in menu.items():
            for j in D.members(cover):
                options[j].append((cover,len(events)))
    @lru_cache(None)
    def visit(remaining):
        if not remaining:
            return 0
        j=min(D.members(remaining),key=lambda x:len(options[x]))
        return min([w+visit(remaining&~s) for s,w in options[j]]+[10**6])
    return visit(universe)


def tiny():
    r=M.rng('cover')
    for test in range(400):
        groups=[]
        raw=[]
        for i in range(3):
            vals=[r.randrange(1<<5) for j in range(3)]
            choices={}
            for subset in all_subsets(range(3)):
                union=0
                for j in subset:
                    union|=vals[j]
                choices.setdefault(union,tuple((i,j) for j in subset))
            groups.append(choices)
            raw.extend(vals)
        x,n=cheapest(31,groups)
        ct=independent(31,groups)
        # For this toy each observation can be taken independently.
        free=[{v:(j,)} for j,v in enumerate(raw)]
        u,n=cheapest(31,free)
        assert independent(31,free)==ct
        target=10**6
        for items in all_subsets(raw):
            value=0
            for z in items:
                value|=z
            if value==31:
                target=len(items)
                break
        assert target==ct==(len(u) if u else 10**6)==(len(x) if x else 10**6)
    return 400


@lru_cache(None)
def tables():
    return [(L.Cell(i),O.tables(i)[0],O.menu(82,L.Cell(i).C)[0]) for i in range(0,48,2)]


@lru_cache(60000)
def cover(is_reset,d9,d):
    original=other=0
    at=0
    for c,table,reps in tables():
        ys=d9 if c.start==0 else d
        bits=(1<<len(reps))-1
        passed=O.mask(ys,c.A,table)
        for j in range(2):
            if is_reset and j:
                passed=O.mask(ys,c.A+1,table)
            original|=int(not (passed&1))<<(c.cid+j)
            other|=(bits&~passed)<<at
            at+=len(reps)
    assert at==3444
    return original,other


def menu(w,decks):
    groups=defaultdict(dict)
    for p,msg in enumerate(w):
        for i in range(3,len(msg)):
            groups[i,msg[i-1]].setdefault(msg[i],p)
    a,b=[],[]
    for (i,g),nexts in sorted(groups.items()):
        direct={}
        sub={}
        for values in all_subsets(sorted(nexts)):
            ys=[tuple(sorted(deck.index(z)-int(deck.index(g)<deck.index(z)) for z in values))
                for deck in (decks['D9'],decks['D'])]
            old,shift=cover(i==3,*ys)
            events=tuple((i,nexts[z]) for z in values)
            if old:
                direct.setdefault(old,events)
            if shift:
                sub[frozenset(events)]=shift
        if direct:
            a.append(direct)
        if sub:
            b.append(sub)
    return a,b


def shrink(menus):
    full=(1<<3444)-1
    chosen=[max(x,key=len) for x in menus]
    def join(skip=-1):
        mask=0
        for i,x in enumerate(chosen):
            if i!=skip:
                mask|=menus[i].get(x,0)
        return mask
    missing=full^join()
    if missing:
        return None,bin(missing).count('1')
    for i in reversed(range(len(chosen))):
        needed=full^join(i)
        for obs in sorted(chosen[i],reverse=True):
            take=chosen[i]-{obs}
            if not (needed&~menus[i].get(take,0)):
                chosen[i]=take
    assert join()==full
    for i,x in enumerate(chosen):
        if x:
            other=join(i)
            assert all(other|menus[i].get(x-{event},0)!=full for event in x)
    return sorted(set.union(set(),*chosen)),0


def solve(w,decks):
    choices,menus=menu(w,decks)
    best,n=cheapest((1<<48)-1,choices)
    opt=independent((1<<48)-1,choices)
    assert opt==(len(best) if best is not None else 10**6)
    shifted,left=shrink(menus)
    return dict(observations=best,states=n,rotation=shifted,miss=left)


if __name__=='__main__':
    M.prepare()
    report={'tiny':tiny(),'packets':{}}
    print(report['tiny'],flush=True)
    for name,w,d in M.packets(M.prepare(True)):
        if name in ('R0','eyes'):
            t=process_time()
        out=solve(w,d)
        report['packets'][name]=out
        print(name,out['observations'],out['states'],len(out['rotation'] or []),out['miss'],flush=True)
        report['eyes' if name=='eyes' else 'nulls']=process_time()-t
        assert process_time()-t<24
    M.save('compact',report)
