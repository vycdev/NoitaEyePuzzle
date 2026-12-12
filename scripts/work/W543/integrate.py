"""Finite-population CDF bounds by exact integer convolutions."""
from fractions import Fraction
from screen import *
from extrema import fixed, SCALE
from math import prod

UNIT = SCALE//10
PAD = 5000  # log roundoff and conversion, in 1/SCALE units of total log


def pack(freq,width):
    return int.from_bytes(b"".join(x.to_bytes(width,"little") for x in freq),"little")


def evaluate(freq,x,p):
    y = 0
    for v in reversed(freq):
        y = (y*x+v)%p
    return y


def convolution(histograms):
    masses = list(map(sum,histograms))
    total = prod(masses)
    width = (total.bit_length()+7)//8
    length = 1+sum(len(v)-1 for v in histograms)
    polys = [pack(v,width) for v in histograms]
    while len(polys)>1:
        polys.sort(key=int.bit_length)
        x = polys.pop(0)
        polys[0] *= x
    raw = polys[0].to_bytes(length*width,"little")
    dist = [int.from_bytes(raw[i:i+width],"little") for i in range(0,len(raw),width)]
    assert sum(dist)==total
    moment = lambda a: sum(i*n for i,n in enumerate(a))
    assert moment(dist)==sum(moment(a)*(total//n) for a,n in zip(histograms,masses))
    for x,p in [(73,1000000007),(202612,2147483647)]:
        assert evaluate(dist,x,p)==prod(evaluate(a,x,p) for a in histograms)%p
    return dist


def bounds(samples,cut,unit=UNIT,pad=PAD):
    histograms = []
    offset = 0
    for v in samples:
        bins = Counter(x//unit for x in v)
        lo = min(bins)
        offset += lo
        histograms.append([bins[i] for i in range(lo,max(bins)+1)])
    dist = convolution(histograms)
    def below(limit):
        return sum(dist[:max(0,(limit-1)//unit-offset+1)])
    return below(cut-len(samples)*unit-pad),below(cut+pad),sum(dist)


def verify():
    rng = seed("integrate",0)
    for _ in range(60):
        samples = [[rng.randrange(-25,0) for _ in range(rng.randrange(2,5))]
                   for _ in range(rng.randrange(2,7))]
        cut = rng.randrange(-25*len(samples),0)
        exact = [sum(xs) for xs in itertools.product(*samples)]
        for unit in (1,3,7):
            a,b,n = bounds(samples,cut,unit,0)
            assert a<=sum(x<cut for x in exact)<=b and n==len(exact)


def main():
    start = time.monotonic()
    verify()
    thresholds = json.loads((OUT/"screen.json").read_text())["threshold"]
    ext = json.loads((OUT/"extrema.json").read_text())
    res = {}
    for j in LANG:
        book = load(j)
        cost = fixed(book,PALETTES[j])
        high = ext[j+"-rival"]
        ceiling = high["rows"][str(high["runo"])]["total"]
        for phase,rs,cut in (("cal",range(17,26),ceiling+PAD),
                             ("test",range(26,51),round(thresholds[j]*1000*SCALE))):
            rows = {}
            for r in rs:
                seq = list(itertools.accumulate(map(cost,quads(ranks(book[r].text))),initial=0))
                samples = [[b-a for a,b in zip(seq,seq[n-3:])] for n in LENGTHS]
                a,b,n = bounds(samples,cut)
                assert a<=b<=n and n==prod(map(len,samples))
                if phase=="test":
                    a,b = n-b,n-a
                rows[r] = [a,b,n]
            lo,hi = [sum(Fraction(row[k],row[2]) for row in rows.values())/len(rs)
                     for k in (0,1)]
            summary = dict(counts=rows,lower=float(lo),upper=float(hi))
            if phase=="cal":
                with __import__("decimal").localcontext() as ctx:
                    ctx.prec = 40
                    from decimal import Decimal
                    p = Decimal(hi.numerator)/hi.denominator
                    summary["tail"] = str(sum(math.comb(256,k)*p**k*(1-p)**(256-k)
                                              for k in range(26,257))) if p else "0"
            print(j,phase,summary["lower"],summary["upper"],summary.get("tail"),flush=True)
            res[j+"-"+phase] = summary
    res["seconds"] = time.monotonic()-start
    write("integrate.json",res)


if __name__=="__main__":
    main()
