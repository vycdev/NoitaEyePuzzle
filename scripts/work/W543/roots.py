"""Upper fractional moments of the conditional counting bound."""
from screen import *
from letter_bound import weights, factorial, prod, Decimal, localcontext, ROUND_CEILING


def up(n):
    return math.isqrt(n-1)+1


def main():
    start = time.monotonic()
    report = json.loads((OUT/"screen.json").read_text())
    first = json.loads((OUT/"letter_bound.json").read_text())
    out = {}
    with localcontext() as ctx:
        ctx.prec = 48
        ctx.rounding = ROUND_CEILING
        for j,src in (LANG,LANG[::-1]):
            book = load(src)
            cut = report["threshold"][j]
            factor = ((-Decimal.from_float(cut)+Decimal("1e-10"))*1000).exp().next_plus()
            den = prod(map(factorial,LENGTHS))
            full = {}
            for r in range(26,51):
                s = ranks(book[r].text)
                grid = [list(weights(s,n)) for n in LENGTHS]
                const = factor/den
                vals = []
                for k in range(5):
                    if k:
                        grid = [list(map(up,v)) for v in grid]
                        const = const.sqrt().next_plus()
                    vals.append(min(Decimal(1),const*prod(map(sum,grid))/prod(map(len,grid))))
                assert abs(vals[0]/Decimal(first[j]["by_runo"][str(r)])-1)<Decimal("1e-38")
                full[r] = vals
            result = sum(min(a) for a in full.values())/25
            print(j,result,max(min(a) for a in full.values()),flush=True)
            out[j] = dict(bound=str(result),grid={r:list(map(str,a)) for r,a in full.items()})
    out["seconds"] = time.monotonic()-start
    write("roots.json",out)


if __name__=="__main__":
    main()
