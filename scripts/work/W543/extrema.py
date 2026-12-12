"""Attainable extrema, using fixed-point log prefixes and a direct float replay."""
import decimal
import functools
from screen import *
import recount543 as replay

SCALE = 10**14


@functools.lru_cache(None)
def logint(n):
    return int(round(decimal.Decimal(n).ln()*SCALE))


def fixed(book, size):
    counts = Counter(q for r in range(1,17) for q in quads(ranks(book[r].text)))
    contexts = Counter()
    for q,n in counts.items():
        contexts[q[:3]] += n
    def cost(q):
        return logint(counts[q]+1)-logint(contexts[q[:3]]+size)
    return cost


def scan(verse, other, cost, model, opt):
    s = verse.text
    assert s == other[0]
    prefix = list(itertools.accumulate(map(cost,quads(ranks(s))),initial=0))
    direct = model.series(s)
    coords,values = [],[]
    error = 0
    for n in LENGTHS:
        span = n-3
        windows = [v-u for u,v in zip(prefix,prefix[span:])]
        best = opt(windows)
        i = windows.index(best)
        coords.append(i)
        values.append(best)
        replayed = opt(sum(direct[k:k+span]) for k in range(len(s)-n+1))
        error = max(error,abs(best/SCALE-replayed),abs(best/SCALE-sum(direct[i:i+span])))
    assert error < 1e-9
    return dict(windows=sum(len(s)-n+1 for n in LENGTHS), starts=coords,
                total=sum(values), by_length=values, score=sum(values)/(1000*SCALE),
                max_body_error=error)


def main():
    start = time.monotonic()
    books = {k:load(k) for k in LANG}
    other = {k:replay.parse(k) for k in LANG}
    tables = train(books)
    out = {}
    for j,rival in (LANG,LANG[::-1]):
        cost = fixed(books[j],PALETTES[j])
        model = replay.Model(other[j],26 if j=="EN" else 29)
        for label,src,rs,opt in (("rival",rival,range(26,51),max),
                                 ("native",j,range(26,51),min),
                                 ("cal",j,range(17,26),min)):
            rows = {r:scan(books[src][r],other[src][r],cost,model,opt) for r in rs}
            for r,row in rows.items():
                p = [books[src][r].text[i:i+n] for i,n in zip(row["starts"],LENGTHS)]
                assert abs(row["score"]-score(p,j,tables))<1e-10
            win = opt(rows,key=lambda r:rows[r]["total"])
            print(j,label,win,rows[win]["score"],sum(x["windows"] for x in rows.values()),
                  max(x["max_body_error"] for x in rows.values()),flush=True)
            out[j+"-"+label] = dict(runo=win,rows=rows)
    out.update(seconds=time.monotonic()-start,scale=SCALE)
    write("extrema.json",out)


if __name__=="__main__":
    main()
