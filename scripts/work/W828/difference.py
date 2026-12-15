"""A shift selected by arbitrary complete prior words, empty allowed.
Run from root with python3 -B scripts/work/W828/difference.py. Only CSV input.
"""
from collections import Counter, defaultdict
from functools import lru_cache
import itertools as it
import json
from pathlib import Path
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"W753"))
import certificate as source

BASE=Path("results/work/W828")
LIMIT=2_000_000


def direct(rows,n,deadline):
    # Recursively strip shared characters, then partition by consumed word.
    # A branch bound is an existing feasible upper bound. No path is saved.
    branches=0
    best=n-1

    def go(active,paid):
        nonlocal branches,best
        if not active:
            best=len(paid)
            return
        group=active[-1]
        while len(group)>1 and len({row[0] for row in group})==1:
            group=tuple(row[1:] for row in group if len(row)>1)
        if len(group)<=1:
            return go(active[:-1],paid)
        options=[]
        for z in range(n):
            new=paid.copy()
            kids=defaultdict(list)
            for row in group:
                word,_,tail=row.partition(bytes([z]))
                new.update((v-z)%n for v in word)
                if len(new)>=best:
                    break
                if tail:
                    kids[word].append(tail)
            else:
                options.append((new,[tuple(v) for v in kids.values() if len(v)>1]))
        for total,children in sorted(options,key=lambda pair:len(pair[0])):
            if len(total)>=best:
                continue
            if branches>=LIMIT or time.process_time()>=deadline:
                raise TimeoutError
            branches+=1
            go(active[:-1]+children,total)
    try:
        # All nonzero residues always suffice. With a fixed space digit
        # every input decodes, including empty words and terminal suffixes.
        go([tuple(rows)],set())
    except TimeoutError:
        return None,branches
    return best,branches


def trie(rows,n,deadline):
    # Build edges from a trie of raw positions. No search over word boundaries
    # inside unary chains: such a chain can be emitted entirely as spaces.
    positions=defaultdict(list)
    for row in rows:
        for i,v in enumerate(row):
            positions[row[:i]].append(v)
    children={p:set(v) for p,v in positions.items()}
    cost=0

    @lru_cache(None)
    def fork(p):
        while p in children and len(children[p])==1:
            p+=bytes(children[p])
        return p

    def edge(p,b):
        todo=[p]
        letters=0
        targets=set()
        while todo:
            u=todo.pop()
            for v in children.get(u,()):
                q=u+bytes([v])
                if v==b:
                    child=fork(q)
                    if child in children:
                        targets.add(child)
                else:
                    letters|=1<<((n+v-b)%n)
                    todo.append(q)
        return letters,targets

    def compact(pool):
        out=[]
        for v in sorted(set(pool),key=source.count):
            if not any(w&v==w for w in out):
                out.append(v)
        return out

    @lru_cache(None)
    def supports(p):
        nonlocal cost
        if p not in children:
            return [0]
        all_masks=[]
        for b in range(n):
            if cost>=LIMIT or time.process_time()>deadline:
                raise TimeoutError
            cost+=1
            base,targets=edge(p,b)
            pool=[base]
            for t in sorted(targets):
                options=supports(t)
                cost+=len(options)*len(pool)
                if cost>LIMIT:
                    raise TimeoutError
                pool=compact(x|y for x in pool for y in options)
            all_masks.extend(pool)
        return compact(all_masks)
    try:
        best=min(map(source.count,supports(fork(b""))))
    except TimeoutError:
        best=None
    return best,cost


def brute(rows,n,cap):
    # Forward enumeration of every letter set and every digit, no trimming.
    # Equal digits at corresponding letters may or may not be delimiters.
    def go(group,chart):
        if not group:
            return True
        for d in range(n):
            tails=defaultdict(list)
            valid=True
            for row in group:
                word=[]
                for i,z in enumerate(row):
                    ch=(z-d)%n
                    if not ch:
                        if i+1<len(row):
                            tails[tuple(word)].append(row[i+1:])
                        break
                    if ch not in chart:
                        valid=False
                        break
                    word.append(ch)
                if not valid:
                    break
            if valid and all(go(grp,chart) for grp in tails.values()):
                return True
        return False
    return any(go(rows,v) for v in it.combinations(range(1,n),cap))


def controls():
    t0=time.process_time()
    counts=Counter()
    for n,lens in [(3,(2,2,2)),(3,(3,3,2)),(4,(3,2,2))]:
        for rows in it.product(*(map(bytes,it.product(range(n),repeat=k)) for k in lens)):
            cost=next(c for c in range(n) if brute(rows,n,c))
            x=direct(rows,n,t0+45)[0]
            y=trie(rows,n,t0+45)[0]
            assert x==y==cost,(rows,n,x,y,cost)
            counts[cost]+=1
    return dict(counts=counts,cpu=time.process_time()-t0)


def main():
    c=controls()
    print(c,flush=True)
    t0=time.process_time()
    results={}
    for name,rows in source.packets():
        a,na=direct(rows,82,t0+57)
        b,nb=trie(rows,82,t0+57)
        if a is not None and b is not None:
            assert a==b
        results[name]=[a,b,na,nb]
    out=dict(controls=c,packets=results,cpu=time.process_time()-t0)
    print(results, out["cpu"])
    if "--save" in sys.argv:
        (BASE/"difference.json").write_text(json.dumps(out,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
