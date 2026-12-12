"""Count possible calling arrangements by probability mass, without Monte Carlo."""
from screen import *
from decimal import Decimal, localcontext, ROUND_CEILING
from math import factorial, prod, lgamma


def triples(a,b,c):
    # a distinct letters, b with >=2 copies, c with >=3
    return a*(a-1)*(a-2)+3*b*(a-1)+c


def weights(s,n):
    # Common denominator n!, update product of multiplicity factorials.
    counts = [0]*26
    for v in s[:n]:
        counts[v] += 1
    f = prod(map(factorial,counts))
    levels = [0]+[sum(v>=k for v in counts) for k in (1,2,3)]
    yield triples(*levels[1:])*f
    for a,b in zip(s,s[n:]):
        if a!=b:
            old = counts[a]
            counts[a] -= 1
            counts[b] += 1
            new = counts[b]
            f = f*new//old
            if old<=3:
                levels[old] -= 1
            if new<=3:
                levels[new] += 1
        yield triples(*levels[1:])*f


def independent(s):
    c = Counter(s)
    t = sum(all(c[k]>=v for k,v in Counter(q).items())
            for q in itertools.product(c,repeat=3))
    return math.log(t)+sum(lgamma(v+1) for v in c.values())-lgamma(len(s)+1)


def verify():
    cases = 0
    for s in ("AAAAAAAA","AAABBCDA","AABBAABB","ABCABACC","DDABCAAA"):
        for n in (4,6,8):
            for i,w in enumerate(weights(ranks(s),n)):
                b = s[i:i+n]
                arr = set(itertools.permutations(b))
                t = len({v[:3] for v in arr})
                assert w*len(arr)==t*factorial(n)
                # Proper four-symbol model, high probability of copying previous.
                mass = [prod(.85 if x==y else .05 for x,y in zip(v[2:],v[3:])) for v in arr]
                assert math.fsum(mass)<=t+1e-10
                for p in (.8,.4,.05,.01,.001):
                    assert sum(m>=p for m in mass)*p<=t+1e-10
                cases += 1
    return cases


def main():
    start = time.monotonic()
    report = json.loads((OUT/"screen.json").read_text())
    rows = json.loads((OUT/"packets.json").read_text())
    out = dict(tiny=verify())
    den = prod(map(factorial,LENGTHS))
    with localcontext() as ctx:
        ctx.prec = 48
        ctx.rounding = ROUND_CEILING
        for j,src in (LANG,LANG[::-1]):
            book = load(src)
            cut = report["threshold"][j]
            factor = ((-Decimal.from_float(cut)+Decimal("1e-10"))*1000).exp().next_plus()
            full = {}
            limits = [None]*512
            err = 0
            for r in range(26,51):
                s = ranks(book[r].text)
                grid = [list(weights(s,n)) for n in LENGTHS]
                bound = factor*prod(map(sum,grid))/(den*prod(map(len,grid)))
                full[r] = min(Decimal(1),bound)
                for i,row in enumerate(rows[src]["test"]):
                    if row["r"]!=r:
                        continue
                    a = prod(v[x] for v,x in zip(grid,row["starts"]))
                    limits[i] = min(Decimal(1),factor*a/den)
                    alt = 0
                    for k,(n,x) in enumerate(zip(LENGTHS,row["starts"])):
                        b = s[x:x+n]
                        counts = Counter(b)
                        # Number of strings starting with 3 distinct, a pair, or a triple.
                        u = len(counts)
                        t = math.perm(u,3)+sum(3*(u-1)*(v>=2)+(v>=3) for v in counts.values())
                        alt += math.log(t)+sum(lgamma(v+1) for v in counts.values())-lgamma(n+1)
                        if i==0:
                            assert abs(independent(b)-(math.log(grid[k][x])-lgamma(n+1)))<1e-9
                    err = max(err,abs(alt-(math.log(a)-math.log(den))))
            assert err<1e-9
            res = dict(max_packet=str(max(limits)),sum512=str(sum(limits)),
                       overall=str(sum(full.values())/25),max_error=err)
            print(j,res,flush=True)
            out[j] = dict(**res,by_runo={r:str(v) for r,v in full.items()},
                          by_packet=list(map(str,limits)))
    out["seconds"] = time.monotonic()-start
    write("letter_bound.json",out)


if __name__=="__main__":
    main()
