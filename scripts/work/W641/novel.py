"""Leave-one-runo-out calibration and tolerant support test."""
from collections import Counter
from itertools import accumulate
from time import monotonic
import subprocess
import json
from main import ALPHABET, TMP, OUT, eyes, books
from words import code, grams, alphabetic, encrypt, BROAD


def quantiles(data,lengths):
    tally=Counter()
    for book in data.values():
        for poem in book:
            tally.update(set(grams(alphabetic(poem))))
    report={}
    for lang,book in data.items():
        cuts=[]
        for n in lengths:
            size=n-3
            hist=Counter()
            for poem in book:
                bad=[int(tally[w]==1) for w in grams(alphabetic(poem))]
                prefix=[0]+list(accumulate(bad))
                value=sum(bad[:size])
                hist[value]+=1
                for i in range(size,len(bad)):
                    value+=bad[i]-bad[i-size]
                    assert value==prefix[i+1]-prefix[i-size+1]
                    hist[value]+=1
            total=sum(hist.values())
            q=next(i for i in sorted(hist) if 100*sum(c for j,c in hist.items() if j<=i)>=99*total)
            cuts.append(dict(limit=q,total=total,pass_count=sum(c for j,c in hist.items() if j<=q)))
        report[lang]=cuts
    return report,sorted(map(code,tally))


def main():
    start=monotonic()
    data=dict(books())
    rows=eyes()[2]
    stats,g=quantiles(data,list(map(len,rows)))
    limits=[max(a["limit"],b["limit"]) for a,b in zip(stats["EN"],stats["FI"])]
    print(limits,flush=True)
    jobs=[[ALPHABET.index(c.upper())+1 if c.isalpha() else 0 for c in ALPHABET]+
          [len(g)]+g+[len(BROAD)]+BROAD]
    for book in data.values():
        for s,row,t in zip(book,rows,limits):
            jobs.append([len(row),t,0]+encrypt(s[:len(row)]))
    for row,t in zip(rows,limits):
        jobs.append([len(row),t,1]+row)
    arg="".join(" ".join(map(str,row))+"\n" for row in jobs)
    raw=subprocess.check_output([str(TMP/"novel")],input=arg,text=True)
    parsed=[list(map(int,r.split())) for r in raw.splitlines()]
    assert parsed[:18]==[[len(y)] for y in rows]*2
    table=parsed[18:]
    assert len(table)==9 and all(len(r)==1792 for r in table)
    stats.update(limits=limits,maxima=list(map(max,table)),caps=[r.count(-1) for r in table],
                 full=[r.count(len(y)) for r,y in zip(table,rows)],
                 joint=sum(list(z)==list(map(len,rows)) for z in zip(*table)),
                 seconds=monotonic()-start)
    print({k:v for k,v in stats.items() if k not in data})
    (OUT/"novel.json").write_text(json.dumps(stats)+"\n")


if __name__=="__main__":
    main()
