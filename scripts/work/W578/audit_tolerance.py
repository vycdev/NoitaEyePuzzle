"""Recompute the tolerance order statistic, term series, and calibration CDF."""
from collections import Counter
import itertools
import math
import time
from audit_contrast import bags, judge, ref, OUT, json, choose_for
from audit_train import subtract
from audit_stability import binom

N = 131072


def tail(k):
    # Direct summation of probabilities on log scale, with no geometric bound.
    a = math.lgamma(N+1)
    return math.fsum(math.exp(a-math.lgamma(i+1)-math.lgamma(N-i+1)
                              +i*math.log(.9)+(N-i)*math.log(.1)) for i in range(k,N+1))


def check_prefixes(book,low):
    (pos,ph),(neg,nh) = subtract(book,"FI",29)
    absent = -math.log(29)
    from joins import books_and_tables, base, running
    from train578 import training
    books,pool = books_and_tables()
    _,live,null = training(books,pool)
    delta = 0
    data = {}
    for r in range(17,26):
        s,ids = book[r]
        v = books["FI"][r]
        assert s==v.text
        terms = []
        for i in range(3,len(s)):
            q = s[i-3:i+1]
            direct = 0
            if ids[i]!=ids[i-3]:
                direct = pos.get(q,ph.get(q[:3],absent))-neg.get(q,nh.get(q[:3],absent))-low
            ranks = tuple(base.ranks(q))
            h = 0
            if v.boundaries.intersection((i-2,i-1,i)):
                h = round(10**12*(running.term(ranks,29,live["FI"])-running.term(ranks,29,null["FI"])-low))
            delta = max(delta,abs(h/10**12-direct))
            terms.append(h)
        # Recompute bin counts with rolling windows, use a larger base than W543.
        histograms = []
        shift = 0
        for n in ref.LENS:
            freq = Counter()
            x = sum(terms[:n-3])
            freq[x//10**10] += 1
            for j in range(n-3,len(terms)):
                x += terms[j]-terms[j-(n-3)]
                freq[x//10**10] += 1
            assert sum(freq.values())==len(s)-n+1
            shift += min(freq)
            histograms.append([freq[j] for j in range(min(freq),max(freq)+1)])
        mass = math.prod(map(sum,histograms))
        width = 8*((mass.bit_length()+63)//64)
        poly = math.prod(int.from_bytes(b"".join(x.to_bytes(width,"big") for x in h[::-1]),"big")
                         for h in histograms)
        length = sum(map(len,histograms))-8
        raw = poly.to_bytes(width*length,"big")
        coeffs = [int.from_bytes(raw[i:i+width],"big") for i in range(0,len(raw),width)][::-1]
        assert sum(coeffs)==mass
        # A rounded-down sum at most -10 bins guarantees a negative exact sum.
        # A nonpositive exact sum needs at most 0 bins, including numerical slack.
        data[str(r)] = [sum(n for i,n in enumerate(coeffs) if i+shift<=-10),
                        sum(n for i,n in enumerate(coeffs) if i+shift<=0),mass]
    assert delta<1e-12
    return data,delta


def main():
    t = time.monotonic()
    book = ref.parse("FI")
    measure = judge(book,"FI",29)
    values = []
    for i in range(N):
        g = choose_for("tolerance-FI",i)
        v = bags(book,26+g(25),g)
        _,score = measure(v)
        values.append(score(l+ref.mix(w,g)+u for l,w,u in v))
    rank = math.ceil(.903*N)
    x = sorted(values)[rank-1]
    print("order statistic",x,time.monotonic()-t,flush=True)
    primary = json.loads((OUT/"tolerance.json").read_text())
    assert abs(primary["low"]-x)<1e-10
    p = tail(rank)
    assert p<=primary["tail_upper"]<.001
    data,delta = check_prefixes(book,primary["low"])
    assert data==primary["starts"]
    u = sum(b/n for a,b,n in data.values())/9
    assert abs(u-primary["cdf"][1])<1e-12
    lower = sum(binom(u)[:26])-primary["high_fail"]
    assert abs(lower-primary["pass_lower"])<1e-8
    receipt = dict(order_error=abs(primary["low"]-x),tail=p,max_term_error=delta,
                   recomputed=lower,seconds=time.monotonic()-t)
    print(receipt)
    (OUT/"audit_tolerance.json").write_text(json.dumps(receipt)+"\n")


if __name__=="__main__":
    main()
