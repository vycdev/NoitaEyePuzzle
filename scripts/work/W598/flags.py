"""Parity of repeated pair runs, and a necessary test for arbitrary periods."""
import json
import math
import time
from collections import defaultdict
from circle import check, code, crt, eyes, jump, names, out, partitions


def labels(t,d):
    classes,_ = check([(t,jump(len(t),d))])
    return dict(zip(sorted(set(t)),zip(classes[::2],classes[1::2])))


def flag(seq,period):
    k = 0
    prev = None
    for v in seq:
        k = k+1 if prev==v else 0
        yield v,k%period
        prev = v


def direct(t,p):
    return [i for i in range(len(t)) if legal(t[i:]+t[:i],p)]


def legal(row,p):
    seen = {}
    used = {}
    for a,v in zip(row,flag((p[b] for b in row),2)):
        if seen.setdefault(a,v)!=v or used.setdefault(v,a)!=a:
            return False
    return True


def starts(t,p):
    # At any fixed cut a repetition of one sign cannot be internal.
    choices = set(range(len(t)))
    groups = defaultdict(list)
    for a in p:
        groups[p[a]].append(a)
    for i,a in enumerate(t):
        if a==t[i-1]:
            choices &= {i}
    for v,members in groups.items():
        if len(members)>2:
            return []
        if len(members)==2:
            # All runs of this pair must begin with the same sign.
            initial = {a for i,a in enumerate(t) if p[t[i-1]]!=v and p[a]==v}
            if len(initial)>1:
                return []
            if initial:
                choices -= {i for i,a in enumerate(t) if p[a]==v and a not in initial}
    return sorted(choices)


def witness(t,p):
    pred = defaultdict(dict)
    for i,a in enumerate(t):
        pred[a][t[i-1]] = i
    seen = {}
    for a,row in pred.items():
        if len(row)>1:
            if p[a] in seen:
                b = seen[p[a]]
                u,v = list(row.values())[:2]
                x,y = list(pred[b].values())[:2]
                assert t[u]==t[v]!=t[x]==t[y] and t[u-1]!=t[v-1] and t[x-1]!=t[y-1]
                return [u,v,x,y]
            seen[p[a]] = a
    return None


def controls():
    tested = periodic = 0
    for n in range(2,6):
        words = list(partitions(n))
        for d in range(1,n):
            if math.gcd(n,d)>1:
                continue
            for stride in (1,d):
                seq = [i*stride%n for i in range(n)]
                allowed = [set() for _ in seq]
                for x in words:
                    pairs = [(x[i],x[(i+d)%n]) for i in seq]
                    for i in range(n):
                        for period in range(1,n+1):
                            flags = list(flag(pairs[i:]+pairs[:i],period))
                            order = code(flags[-i:]+flags[:-i])
                            inverse = dict(zip(seq,order))
                            t = code(inverse[j] for j in range(n))
                            row = tuple(t[j] for j in seq)
                            if period==2:
                                allowed[i].add(t)
                            assert witness(row,labels(t,d)) is None
                            periodic += 1
                for t in words:
                    row = tuple(t[j] for j in seq)
                    p = labels(t,d)
                    expect = [i for i,a in enumerate(allowed) if t in a]
                    assert expect==starts(row,p)==direct(row,p)
                    tested += 1
    return tested,periodic


if __name__=='__main__':
    start = time.perf_counter()
    report = dict(controls=controls())
    for arm in ('physical','traversal'):
        obj = report[arm] = {}
        domains = []
        origins = 0
        for name,t in zip(names,eyes()):
            n = len(t)
            passing = {}
            proofs = {}
            for d in range(1,n):
                if math.gcd(d,n)!=1:
                    continue
                stride = 1 if arm=='physical' else d
                row = [t[i*stride%n] for i in range(n)]
                p = labels(t,d)
                good = direct(row,p)
                assert good==starts(row,p)
                if good:
                    passing[d] = good
                origins += n
                w = witness(row,p)
                if w:
                    assert not good
                    proofs[d] = w
            print(arm,name,len(passing),len(proofs),flush=True)
            domains.append((n,list(passing)))
            obj[name] = dict(passing=passing,proofs=proofs)
        obj['common'] = next(crt(domains),None)
        obj['origins'] = origins
    print(report['controls'],time.perf_counter()-start)
    (out/'flags.json').write_text(json.dumps(report)+'\n')
