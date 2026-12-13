"""Finite two-join diagnostic with both word lengths preserved."""
from collections import defaultdict
from functools import lru_cache
import itertools
import time
from joins import LANG, books_and_tables, write, PALETTES, running, base
from train578 import training


def edge_fn(lang,tables):
    @lru_cache(maxsize=400000)
    def edge(s):
        orig = gap = 0
        for q in base.quads(base.ranks(s)):
            a,b,c = (running.term(q,PALETTES[lang],t[lang]) for t in tables)
            orig += round(a*10**9)
            gap += round((b-c)*10**9)
        return orig,gap
    return edge


def totals():
    return [0]*7


def add(v,a,b):
    v[0] += 1
    v[1] += a>0
    v[2] += a==0
    v[3] += a
    v[4] += b>0
    v[5] += b==0
    v[6] += b


def enumerate_switches(book,edge):
    known = {(a,b) for k in range(1,17) for a,b in zip(book[k].words,book[k].words[1:])}
    groups = {name:[defaultdict(totals),defaultdict(totals)] for name in ("all","unseen")}
    for r in range(26,51):
        words = book[r].words
        lengths = defaultdict(list)
        for i,(a,b) in enumerate(zip(words,words[1:])):
            if min(len(a),len(b))>=3:
                lengths[f"{len(a)},{len(b)}"].append((i,a,b,edge(a[-3:]+b[:3])))
        for key,pairs in lengths.items():
            for (i,a,b,x),(j,c,d,y) in itertools.combinations(pairs,2):
                if j==i+1 or a==c or b==d:
                    continue
                z,w = edge(a[-3:]+d[:3]),edge(c[-3:]+b[:3])
                u = x[0]+y[0]-z[0]-w[0]
                v = x[1]+y[1]-z[1]-w[1]
                for name in ("all","unseen"):
                    if name=="unseen" and ((a,b) in known or (c,d) in known or
                                           (a,d) in known or (c,b) in known):
                        continue
                    add(groups[name][0][r],u,v)
                    add(groups[name][1][key],u,v)
    return groups


def summary(groups):
    out = {}
    for mode in ("all","unseen"):
        common = set.intersection(*(set(groups[l][mode][1]) for l in LANG))
        for lang in LANG:
            runos,strata = groups[lang][mode]
            assert len(runos)==25
            total = list(map(sum,zip(*runos.values())))
            assert total==list(map(sum,zip(*strata.values())))
            def mean(rows):
                return [[sum((x[k]+.5*x[k+1])/x[0] for x in rows)/len(rows),
                         sum(x[k+2]/x[0] for x in rows)/(len(rows)*6e9)] for k in (1,4)]
            out[lang+"-"+mode] = dict(n=total[0],common=len(common),pooled=mean([total]),
                                        runos=mean(list(runos.values())),
                                        lengths=mean([strata[k] for k in sorted(common)]))
    return out


if __name__=="__main__":
    start = time.monotonic()
    books,pool = books_and_tables()
    tables = training(books,pool)
    groups = {l:enumerate_switches(books[l],edge_fn(l,tables)) for l in LANG}
    metrics = summary(groups)
    write("switch.json",dict(groups=groups,metrics=metrics,seconds=time.monotonic()-start))
    print(metrics)
