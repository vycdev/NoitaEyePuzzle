"""Preserve all known breaks, match moved indices and cycles."""
from collections import defaultdict
import hashlib
import json
import time
from joins import LANG, OUT, sample, books_and_tables, intervals, write, scores
from rank578 import scorer
from train578 import training
from contrast578 import judge


def buckets(cut):
    w,a,b = cut
    groups = defaultdict(list)
    for i in range(a,b):
        groups[len(w[i])].append(i)
    return [groups[k] for k in sorted(groups) if len(groups[k])>1]


def rearrange(cuts,groups,g):
    orders = []
    for (w,a,b),sets in zip(cuts,groups):
        p = list(range(len(w)))
        for block in sets:
            vals = block.copy()
            g.shuffle(vals)
            for i,j in zip(block,vals):
                p[i] = j
        orders.append(p)
    return orders


def conjugate(orders,g):
    out = []
    for p in orders:
        active = [i for i,j in enumerate(p) if i!=j]
        z = active.copy()
        g.shuffle(z)
        renamed = dict(zip(active,z))
        q = p.copy()
        for i in active:
            q[renamed[i]] = renamed[p[i]]
        assert sorted(q)==list(range(len(p)))
        assert [i for i,j in enumerate(q) if i!=j]==active
        out.append(q)
    return out


def apply(cuts,orders):
    return [[w[i] for i in p] for (w,a,b),p in zip(cuts,orders)]


def changes(cuts,orders):
    counts = [0]*6
    for (w,a,b),p in zip(cuts,orders):
        for i in range(a,b):
            counts[0] += 1
            counts[1] += i!=p[i]
            counts[2] += w[i]!=w[p[i]]
            counts[3] += len(w[i])!=len(w[p[i]])
            if i>a:
                counts[4] += 1
                counts[5] += p[i]!=p[i-1]+1
    return counts


def main():
    t = time.monotonic()
    books,tables = books_and_tables()
    _,actual,control = training(books,tables)
    primary = json.loads((OUT/"primary.json").read_text())
    contrast = json.loads((OUT/"train.json").read_text())
    report,groups = {},{}
    for lang in LANG:
        ranker = scorer(lang,tables[lang])
        gap = judge(lang,actual,control)
        threshold = primary[lang]["cutoffs"][1],contrast[lang]["cutoffs"][2]
        rows = []
        groups[lang] = [[] for _ in range(25)]
        for i in range(800):
            g,r,x,cuts = sample(books[lang],lang,"mask",i,26+i//32)
            parts = list(map(buckets,cuts))
            order = rearrange(cuts,parts,g)
            rival = conjugate(order,g)
            moves = [changes(cuts,k) for k in (order,rival)]
            assert moves[0][3]==0
            packets = [[w for w,a,b in cuts],apply(cuts,order),apply(cuts,rival)]
            vals = [scores(p,lang,tables[lang])[1] for p in packets]+[gap(p) for p in packets]
            targets = list(map(ranker,packets))
            refs = [ranker(apply(cuts,rearrange(cuts,parts,g))) for _ in range(199)]
            ranks = [1+sum(y>=v for y in refs) for v in targets]
            calls = [int(v>=threshold[j//3]) for j,v in enumerate(vals)]+[int(k<=10) for k in ranks]
            groups[lang][r-26].append(calls)
            rows.append([vals,ranks,moves,hashlib.sha256(str(targets+refs).encode()).hexdigest()])
        write(lang+"_mask.json",rows)
        stats = [list(map(sum,zip(*(v[2][k] for v in rows)))) for k in range(2)]
        counts = list(map(sum,zip(*(z for runo in groups[lang] for z in runo))))
        report[lang] = dict(counts=counts,changes=stats,thresholds=threshold,
                            passed=[a>=640 and b<=80 for a,b in zip(counts[::3],counts[1::3])])
        print(lang,report[lang],time.monotonic()-t,flush=True)
    report["ci"] = intervals(groups,"boot-J")
    report["seconds"] = time.monotonic()-t
    write("mask.json",report)


if __name__=="__main__":
    main()
