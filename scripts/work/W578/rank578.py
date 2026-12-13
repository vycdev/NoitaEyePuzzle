"""One fixed Monte Carlo order test with oracle word breaks."""
from functools import lru_cache
import hashlib
import time
from joins import LANG, books_and_tables, sample, permute, intervals, write, running, PALETTES, base

SCALE = 10**9


def scorer(lang,table):
    @lru_cache(maxsize=400000)
    def incoming(h,w):
        return sum(round(running.term(q,PALETTES[lang],table)*SCALE)
                   for q in base.quads(base.ranks(h+w)))

    def score(packet):
        total = 0
        for body in packet:
            history = ""
            for word in body:
                total += incoming(history,word[:3])
                history = word[-3:] if len(word)>=3 else (history+word)[-3:]
        return total
    return score


def blocks(cuts,g):
    out = []
    for w,a,b in cuts:
        pieces = [w[i:min(i+2,b)] for i in range(a,b,2)]
        g.shuffle(pieces)
        out.append(w[:a]+[s for p in pieces for s in p]+w[b:])
    return out


def evaluate(cuts,g,score):
    targets = [score([w for w,a,b in cuts]),score(permute(cuts,g)),
               score(permute(cuts,None)),score(blocks(cuts,g))]
    refs = [score(permute(cuts,g)) for _ in range(199)]
    ranks = [1+sum(y>=x for y in refs) for x in targets]
    signature = hashlib.sha256(str(targets+refs).encode()).hexdigest()
    return ranks,signature


def main():
    t = time.monotonic()
    books,tables = books_and_tables()
    report,groups = {},{}
    for lang in LANG:
        score = scorer(lang,tables[lang])
        groups[lang] = [[] for _ in range(25)]
        rows = []
        for i in range(800):
            g,r,x,cuts = sample(books[lang],lang,"rank",i,26+i//32)
            ranks,digest = evaluate(cuts,g,score)
            groups[lang][r-26].append([int(k<=10) for k in ranks])
            rows.append([r,x,ranks,digest])
        write(lang+"_rank.json",rows)
        counts = [list(map(sum,zip(*v))) for v in groups[lang]]
        totals = list(map(sum,zip(*counts)))
        report[lang] = dict(clusters=counts,counts=totals,passed=totals[0]>=640 and totals[1]<=80)
        print(lang,totals,time.monotonic()-t,flush=True)
    report["ci"] = intervals(groups,"boot-D")
    report["seconds"] = time.monotonic()-t
    write("rank.json",report)


if __name__=="__main__":
    main()
