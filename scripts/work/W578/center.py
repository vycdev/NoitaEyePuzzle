"""Average every possible join over the whole-word permutation group."""
from functools import lru_cache
import itertools
import json
import math
import time
from joins import (LANG, OUT, books_and_tables, sample, intervals, write, quantile,
                   base, running, PALETTES)


def edge_function(lang,table):
    @lru_cache(maxsize=300000)
    def edge(suffix,middle,prefix):
        # Four letters, first token supplies i>=1, last supplies j>=1.
        length = 4-len(middle)
        q = [suffix[-i:]+middle+prefix[:length-i]
             for i in range(max(1,length-len(prefix)),min(length-1,len(suffix))+1)]
        return len(q),math.fsum(running.term(tuple(base.ranks(s)),PALETTES[lang],table) for s in q)
    return edge


def expectation(cut,edge):
    w,a,b = cut
    m = b-a
    assert m>=4
    movable = range(a,b)
    # Index i can precede j. There are zero, one or two entire intervening words.
    # Group lengths and totals by denominator so only a few divisions are needed.
    small = [k for k in movable if len(w[k])<=2]
    single = [k for k in small if len(w[k])==1]
    chunks = [()]+[(k,) for k in small]+list(itertools.permutations(single,2))
    suffix = [s[-3:] for s in w]
    prefix = [s[:3] for s in w]
    totals = [[],[],[],[]]
    counts = [0]*4
    for inner in chunks:
        mid = "".join(w[k] for k in inner)
        # Both endpoints movable: contract the block to one item.
        # One endpoint fixed: lock the others at that edge.
        # Either way, d=len(inner)+1 factors in the denominator.
        d = len(inner)+1
        for i in range(b):
            if i in inner:
                continue
            for j in range(a,len(w)):
                if j==i or j in inner or (i<a and j==b):
                    continue
                n,x = edge(suffix[i],mid,prefix[j])
                counts[d] += n
                totals[d].append(x)
    terms = math.fsum(counts[d]/math.perm(m,d) for d in range(1,4))
    exact_n = sum(map(len,w))-3-sum(max(0,len(s)-3) for s in w)
    assert abs(terms-exact_n)<1e-10
    return math.fsum(math.fsum(totals[d])/math.perm(m,d) for d in range(1,4))


def exhaustive(edge,lang,table):
    worst = 0
    cases = 0
    for words in (["A","T","T","I"],["FOUR","FI","T","A","E"],["RED","NEAR","TO","SEA","SO","AN"]):
        for l,r in itertools.product(([],["EE"]),([],["R"])):
            observed = expectation((l+words+r,len(l),len(l)+len(words)),edge)
            def full(s):
                return math.fsum(running.term(q,PALETTES[lang],table) for q in base.quads(base.ranks(s)))
            internal = math.fsum(map(full,l+words+r))
            actual = math.fsum(full("".join(l+list(p)+r)) for p in itertools.permutations(words))
            worst = max(worst,abs(observed-(actual/math.factorial(len(words))-internal)))
            cases += 1
    assert worst<1e-10
    return cases,worst


def summarize(rows,groups,lang):
    cutoff = quantile([x[1] for x in rows["cal"]],.1)
    groups[lang] = [[] for _ in range(25)]
    for r,*vals in rows["test"]:
        groups[lang][r-26].append([int(x>=cutoff) for x in vals[:3]])
    counts = list(map(sum,zip(*(v for runo in groups[lang] for v in runo))))
    return dict(cutoff=cutoff,counts=counts,passed=counts[0]>=410 and counts[1]<=51)


def main():
    t = time.monotonic()
    report,groups = {},{}
    books,tables = books_and_tables()
    for lang in LANG:
        edge = edge_function(lang,tables[lang])
        checks = exhaustive(edge,lang,tables[lang])
        rows = {"cal":[],"test":[]}
        raw = json.loads((OUT/(lang+".json")).read_text())
        for phase in rows:
            for i,(r,starts,n,*pairs) in enumerate(raw[phase]):
                _,k,x,cuts = sample(books[lang],lang,phase,i)
                assert (k,x)==(r,starts)
                per_body = [expectation(c,edge) for c in cuts]
                mean = math.fsum(per_body)/n
                rows[phase].append([r,*[j-mean for f,j in pairs],per_body])
        write(lang+"_center.json",rows)
        report[lang] = dict(**summarize(rows,groups,lang),exhaustive=checks)
        print(lang,report[lang],time.monotonic()-t,flush=True)
        edge.cache_clear()
    report["ci"] = intervals(groups,"boot-B")
    report["seconds"] = time.monotonic()-t
    write("center.json",report)
    print(report)


if __name__=="__main__":
    main()
