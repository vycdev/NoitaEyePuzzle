"""Restrict training to crossing contexts, with a matched contrast."""
from collections import Counter
import math
import time
from joins import (LANG, LENGTHS, rng, books_and_tables, base, permute, intervals,
                   quantile, running, PALETTES, write, cut)
from rank578 import blocks


def crossing(w):
    # Terms ending at the first three characters of each token.
    prev = ""
    for word in w:
        yield from base.quads(base.ranks(prev+word[:3]))
        prev = (prev+word)[-3:]


def training(books, pooled):
    actual,control = {},{}
    for lang in LANG:
        pos,neg = Counter(),Counter()
        for r in range(1,17):
            w = books[lang][r].words
            pos.update(crossing(w))
            for i in range(32):
                z = w.copy()
                rng("trainnull-"+lang,32*(r-1)+i).shuffle(z)
                neg.update(crossing(z))
        assert sum(neg.values())==32*sum(pos.values())
        actual[lang] = [[*q,n] for q,n in pos.items()]
        control[lang] = [[*q,n/32] for q,n in neg.items()]
    return pooled,running.tables_for(actual),running.tables_for(control)


def scores(packet,lang,tables):
    q = [v for w in packet for v in crossing(w)]
    a,b,c = [math.fsum(running.term(v,PALETTES[lang],t[lang]) for v in q)/len(q)
             for t in tables]
    return a,b,b-c


def main():
    t = time.monotonic()
    books,pooled = books_and_tables()
    tables = training(books,pooled)
    report,groups = {},{}
    for lang in LANG:
        rows = {}
        for phase,n in (("traincal",256),("traintest",512)):
            rows[phase] = []
            for i in range(n):
                g = rng(phase+"-"+lang,i)
                r = g.randint(17,25) if n==256 else g.randint(26,50)
                verse = books[lang][r]
                x = [g.randrange(len(verse.text)+1-j) for j in LENGTHS]
                cuts = [cut(verse,k,j) for k,j in zip(x,LENGTHS)]
                arms = [[w for w,a,b in cuts]]
                if n==512:
                    arms.extend([permute(cuts,g),permute(cuts,None),blocks(cuts,g)])
                rows[phase].append([r,x,*[scores(p,lang,tables) for p in arms]])
        write(lang+"_train.json",rows)
        cuts = [quantile([v[2][k] for v in rows["traincal"]],.1) for k in range(3)]
        groups[lang] = [[] for _ in range(25)]
        for r,x,*values in rows["traintest"]:
            groups[lang][r-26].append([int(pair[k]>=cutoff) for k,cutoff in enumerate(cuts)
                                       for pair in values])
        totals = list(map(sum,zip(*(v for runo in groups[lang] for v in runo))))
        report[lang] = dict(cutoffs=cuts,counts=totals,
                            passed=[a>=410 and b<=51 for a,b in zip(totals[::4],totals[1::4])])
        print(lang,report[lang],flush=True)
    report["ci"] = intervals(groups,"boot-G")
    report["seconds"] = time.monotonic()-t
    write("train.json",report)


if __name__=="__main__":
    main()
