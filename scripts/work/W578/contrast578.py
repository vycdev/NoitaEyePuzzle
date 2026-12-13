"""Fresh replication at the unchanged G contrast cutoffs."""
from functools import lru_cache
import json
import math
import time
from joins import (LANG, OUT, sample, books_and_tables, write, permute, base,
                   running, PALETTES)
from rank578 import blocks
from train578 import training


def judge(lang,actual,control):
    @lru_cache(maxsize=400000)
    def terms(history,head):
        qs = list(base.quads(base.ranks(history+head)))
        return tuple([running.term(q,PALETTES[lang],table[lang]) for q in qs]
                     for table in (actual,control))

    def score(packet):
        live,null = [],[]
        for body in packet:
            history = ""
            for w in body:
                pos,neg = terms(history,w[:3])
                live.extend(pos)
                null.extend(neg)
                history = (history+w)[-3:]
        return math.fsum(live)/len(live)-math.fsum(null)/len(null)
    return score


def main():
    t = time.monotonic()
    books,pooled = books_and_tables()
    _,actual,control = training(books,pooled)
    primary = json.loads((OUT/"train.json").read_text())
    eps = math.sqrt(math.log(16000)/(2*12800))
    report = dict(margin=eps)
    for lang in LANG:
        score = judge(lang,actual,control)
        threshold = primary[lang]["cutoffs"][2]
        cells = [[0]*4 for _ in range(25)]
        # Hex-encoded bit masks retain every call for independent verification.
        flags = []
        for i in range(12800):
            g,r,x,cuts = sample(books[lang],lang,"contrast",i,26+i//512)
            packets = ([w for w,a,b in cuts],permute(cuts,g),permute(cuts,None),blocks(cuts,g))
            code = 0
            for j,p in enumerate(packets):
                if score(p)>=threshold:
                    cells[r-26][j] += 1
                    code += 1<<j
            flags.append(format(code,"x"))
        totals = list(map(sum,zip(*cells)))
        ci = [[max(0,n/12800-eps),min(1,n/12800+eps)] for n in totals]
        rows = json.loads((OUT/(lang+"_witness.json")).read_text())
        extra = json.loads((OUT/(lang+"_extra.json")).read_text())
        transfer = []
        for i,row in enumerate(rows):
            perms = (row or extra[str(i)])[0]
            _,r,x,cuts = sample(books[lang],lang,"test",i)
            before = [w for w,a,b in cuts]
            after = [w[:a]+[w[a+j] for j in p]+w[b:] for (w,a,b),p in zip(cuts,perms)]
            transfer.append([score(before),score(after)])
        paired = [0]*4
        for a,b in transfer:
            paired[2*(a>=threshold)+(b>=threshold)] += 1
        report[lang] = dict(cut=threshold,counts=totals,ci=ci,clusters=cells,
                            passed=ci[0][0]>=.8 and ci[1][1]<=.1,
                            transfer=paired,above=sum(b>a for a,b in transfer))
        write(lang+"_contrast.json",dict(flags="".join(flags),transfer=transfer))
        print(lang,totals,ci,paired,report[lang]["above"],time.monotonic()-t,flush=True)
    report["seconds"] = time.monotonic()-t
    write("contrast.json",report)


if __name__=="__main__":
    main()
