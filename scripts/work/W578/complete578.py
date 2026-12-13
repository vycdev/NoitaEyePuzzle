"""Resolve only the capped packets by spelling-count search."""
from collections import Counter
import itertools
import json
import time
from joins import LANG, OUT, sample, books_and_tables, write, rng, scores
from rank578 import scorer
from witness import improve


class Limit(Exception):
    pass


def complete(cut,score):
    words,a,b = cut
    w = words[a:b]
    forbidden = set(zip(w,w[1:]))
    freq = Counter(w)
    names = sorted(freq)
    n = len(w)
    visited = set()

    def visit(count,last,same):
        state = count,last,same
        if state in visited:
            return None
        if len(visited)>=500000:
            raise Limit
        visited.add(state)
        k = n-sum(count)
        if k==n:
            return []
        for i in sorted(range(len(names)),key=lambda i:(-count[i],i)):
            s = names[i]
            copies = same+(s==w[k])
            if not count[i] or (last,s) in forbidden or copies*5>n:
                continue
            rem = count[:i]+(count[i]-1,)+count[i+1:]
            suffix = visit(rem,s,copies)
            if suffix is not None:
                return [s]+suffix
        return None

    try:
        z = visit(tuple(freq[t] for t in names),None,0)
    except Limit:
        return None,"UNKNOWN",len(visited)
    if z is None:
        return None,"infeasible",len(visited)
    indices = {u:iter([j for j,t in enumerate(w) if u==t]) for u in names}
    p = [next(indices[u]) for u in z]
    best = score([words[:a]+z+words[b:]])
    for _ in range(4):
        old = best
        seed = p.copy()
        for i,j in itertools.combinations(range(n),2):
            q = seed.copy()
            q[j],q[i] = q[i],q[j]
            z = [w[k] for k in q]
            if forbidden.intersection(zip(z,z[1:])) or 5*sum(u==v for u,v in zip(z,w))>n:
                continue
            v = score([words[:a]+z+words[b:]])
            if v>best:
                best,p = v,q
        if best==old:
            break
    return p,"feasible",len(visited)


def main():
    t = time.monotonic()
    report = {}
    books,tables = books_and_tables()
    for lang in LANG:
        rows = json.loads((OUT/(lang+"_witness.json")).read_text())
        raw = json.loads((OUT/(lang+".json")).read_text())["test"]
        score = scorer(lang,tables[lang])
        out = {}
        for i,row in enumerate(rows):
            if row is not None:
                continue
            r,x,n,original,*_ = raw[i]
            _,k,starts,cuts = sample(books[lang],lang,"test",i)
            assert k==r and x==starts
            g = rng("witness-"+lang,i)
            perms = [improve(c,g,score) for c in cuts]
            details = []
            for j,p in enumerate(perms):
                if p is None:
                    perms[j],status,states = complete(cuts[j],score)
                    details.append([j,status,states])
            assert details
            out[i] = details
            if None in perms:
                continue
            before = [w for w,a,b in cuts]
            after = [w[:a]+[w[a+j] for j in p]+w[b:] for (w,a,b),p in zip(cuts,perms)]
            full,join,count = scores(after,lang,tables[lang])
            assert n==count
            rows[i] = [perms,score(after)-score(before),join-original[1],full-original[0]]
        # Store only additional witnesses. Original indices retained by a mapping.
        extra = {i:rows[i] for i in out if rows[i] is not None}
        write(lang+"_extra.json",extra)
        report[lang] = dict(details=out,complete=len(extra),wins=sum(min(row[1:])>0 for row in extra.values()))
        print(lang,report[lang],flush=True)
    report["seconds"] = time.monotonic()-t
    write("extra.json",report)


if __name__=="__main__":
    main()
