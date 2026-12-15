"""Match partially known (L,H0,H1) profiles under a supplied practice G."""
from collections import Counter
import itertools
from random import Random
import time

from common import EXES, frames, order_for, run, verify, write, cpu
from grouping import group
from practice import planted, english, books_for
from repeated import impose
from terminal import cases

PROFILES=list(itertools.product(range(2),range(3),range(3)))


def compatible(partial):
    return [i for i,p in enumerate(PROFILES)
            if all(x is None or x==v for x,v in zip(partial,p))]


def match(partial,n,deadline):
    # At a given tag the same profile may be used by several ranks. If a
    # matching fails, the alternating search gives a set of profiles whose
    # total capacity must increase in every successful completion.
    allowed={r:compatible(p) for r,(p,t) in partial.items()}
    tags={r:t for r,(p,t) in partial.items()}
    groups=[sorted((r for r in partial if tags[r]==t),key=lambda r:len(allowed[r])) for t in range(3)]
    demand=[[0]*3 for _ in PROFILES]
    for r,opts in allowed.items():
        if len(opts)==1:
            demand[opts[0]][tags[r]]+=1
    work=0
    k=(n-1)//3

    def assign(t,cap,extra,answer):
        bins=[[] for _ in PROFILES]
        def augment(r,used):
            for p in allowed[r]:
                if p in used:
                    continue
                used.add(p)
                b=bins[p]
                if len(b)<cap[p]+(extra==(p,t)):
                    b.append(r)
                    return True
                for i,member in enumerate(b):
                    if augment(member,used):
                        b[i]=r
                        return True
            return False
        for r in groups[t]:
            used=set()
            if not augment(r,used):
                return used
        for p,members in enumerate(bins):
            for r in members:
                answer[r]=(PROFILES[p],t)
        return set()

    def search(cap):
        nonlocal work
        if sum(cap)>k or cap in tried:
            return None
        work+=1
        if work%64==0 and time.process_time()>deadline:
            raise TimeoutError
        tried.add(cap)
        selected={}
        for t in range(3):
            need=assign(t,cap,extra,selected)
            if need:
                for p in sorted(need):
                    child=list(cap)
                    child[p]+=1
                    sol=search(tuple(child))
                    if sol:
                        return sol
                return None
        sol=group(selected,n)
        assert sol and len(selected)==len(partial)
        return sol

    for p,t in itertools.product(range(18),range(3)):
        extra=p,t
        cap=[max(row) for row in demand]
        cap[p]=max(1,max(v-(i==t) for i,v in enumerate(demand[p])))
        tried=set()
        found=search(tuple(cap))
        if found:
            return found,work
    return None,work


def completion(g,packet):
    def solve(ev,d,selector,n,deadline):
        forms=[{i:1} for i in range(82)]+[{-1:v} if v else {} for v in g]
        forms[ev[0][1]]={}
        refs={}
        for t,a,s,o,h in ev:
            key=selector[s],o
            row=a,h,d[t]
            if key in refs:
                if not impose(forms,row,refs[key]):
                    return None,0,1
            else:
                refs[key]=row
        keys=sorted(set().union(*(forms[r].keys() for r in selector))-{-1})
        total=0
        for values in itertools.product(range(3),repeat=len(keys)):
            if time.process_time()>deadline:
                raise TimeoutError
            point=dict(zip(keys,values))
            point[-1]=1
            tags={r:sum(point[j]*v for j,v in forms[r].items())%3 for r in selector}
            p={r:[selector[r],None,None] for r in selector}
            for (b,o),(a,h,digit) in refs.items():
                p[o][b+1]=(tags[a]-g[h]-digit)%3
            candidate,work=match({r:(p[r],tags[r]) for r in selector},n,deadline)
            total+=work+1
            if candidate:
                verify(candidate,ev,d,packet,g)
                return candidate,len(keys),total
        return None,len(keys),total
    return solve


def tiny():
    rng=Random(79210)
    outcomes=Counter()
    for n in (4,7):
        books=books_for(n)
        for k in range(120):
            labels,tags=rng.choice(books)
            profiles=[rng.choice(PROFILES) for _ in range((n-1)//3)]
            partial={}
            for r in range(n):
                if rng.randrange(6)==0:
                    continue
                p=profiles[labels[r]] if k%2 else rng.choice(PROFILES)
                p=(p[0],*(v if rng.randrange(2) else None for v in p[1:]))
                partial[r]=(p,tags[r] if k%2 else rng.randrange(3))
            def ok(book):
                labels,tags=book
                entries={}
                for rank,(p,t) in partial.items():
                    if tags[rank]!=t:
                        return False
                    for j,v in enumerate(p):
                        if v is not None and entries.setdefault((labels[rank],j),v)!=v:
                            return False
                return True
            oracle=any(ok(book) for book in books)
            candidate,_=match(partial,n,time.process_time()+2)
            assert bool(candidate)==oracle
            if candidate:
                classes,values,ps=candidate
                assert ok((classes,values))
                for r,(p,t) in partial.items():
                    assert all(u is None or u==v for u,v in zip(p,ps[classes[r]]))
            outcomes['feasible' if oracle else 'empty']+=1
    return outcomes


def main():
    counts=tiny()
    print(counts)
    books,bases=english(),frames.decks()
    start=cpu()
    records=[]
    for i in (7,10):
        info,packet,ev,d,book=planted(i,books,bases)
        letters,tags,profiles=book
        g=[None]*83
        for t,a,s,o,h in ev:
            b=profiles[letters[s]][0]
            g[h]=(tags[a]-d[t]-profiles[letters[o]][1+b])%3
        assert None not in g
        for row,variant,alt,seq in cases(*packet,ev,book,d):
            if (i,row['panel'],row['sign']) not in [(7,0,-1),(10,1,1),(10,1,-1)]:
                continue
            got=[run(exe,alt,d,82,seq,3.8,variant,complete=completion(g,variant)) for exe in EXES]
            a,b=got
            print(i,row['sign'],a['status'],b['status'],a['nodes'],a.get('group_nodes'),a['total_cpu'])
            if a['status'] in ('FEASIBLE','EMPTY') and b['status'] in ('FEASIBLE','EMPTY'):
                for key in ('status','nodes','closed','leaves','paths','depth','covered'):
                    assert a[key]==b[key]
            records.append(dict(seed=info['seed'],panel=row['panel'],sign=row['sign'],walks=got))
    write('matching.json',dict(cpu=cpu()-start,tiny=counts,cases=records))


if __name__=='__main__':
    main()
