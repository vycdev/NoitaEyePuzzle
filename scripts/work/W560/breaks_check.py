"""CSV-only all splits replay. TT must straddle two panels."""
import itertools as it
import json
from time import monotonic
from replay import OUT, read, routes


def main():
    start = monotonic()
    b = read()
    assert all(x!=y for a in b.values() for x,y in zip(a,a[1:]))
    ref = json.loads((OUT/'breaks.json').read_text())
    for form in ('AL','ALl'):
        t = 'PLEASEJUSTTAKEUS'+form+'HOME'
        n = len(t)
        cuts = list(it.combinations(range(1,n),5))
        possible = [c for c in cuts if 10 in c]
        seen = hits = 0
        # Work from final chunk toward first and from the chosen edge inward.
        for ps in routes():
            for end in (False,True):
                strips = [b[p][::-1] if end else b[p] for p in ps[::-1]]
                for d in range(13):
                    for c in possible:
                        seen+=1
                        right = n
                        symbols = []
                        tokens = []
                        for strip,left in zip(strips,c[::-1]+(0,)):
                            for j in range(right-left):
                                z = strip[d+j]
                                u = t[right-1-j if end else left+j]
                                if u in tokens:
                                    if z!=symbols[tokens.index(u)]:
                                        break
                                elif z in symbols:
                                    break
                                else:
                                    tokens.append(u)
                                    symbols.append(z)
                            else:
                                right = left
                                continue
                            break
                        else:
                            hits+=1
        assert seen==416*len(possible)
        assert 416*len(cuts)==ref[form]['total']
        assert hits==len(ref[form]['hits'])
        print(form,seen,hits)
    print(monotonic()-start)


if __name__=='__main__':
    main()
