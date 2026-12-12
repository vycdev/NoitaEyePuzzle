"""Sharp pass-rate-only envelopes for selected readings. Exact rational arithmetic."""
from fractions import Fraction as F
import json
from math import comb
from design import R,save


def bounds(p,f,m):
    n = m-1
    # Draw the number J of passing decoys and then order the J+1 passes.
    # Given P passed, uniform ordering gives it chance 1/(J+1).
    none = (1-f)**n
    middle = p*(1-(1-f)**m)/(m*f)
    check = sum(F(comb(n,j),j+1)*f**j*(1-f)**(n-j) for j in range(m))
    assert p*check==middle
    # Use 32 equiprobable atoms to construct exchangeable marginal extremes
    # (optional random relabeling of decoys leaves every event unchanged).
    def block(start,width):
        return {(start+i)%32 for i in range(width)}
    width = int(32*f)
    natural = block(0,int(32*p))
    cover = set()
    for j in range(m):
        if j==n:
            assert F(len(natural-cover),32)==max(0,p-n*f)
        decoy = block(j*width,width)
        assert F(len(decoy),32)==f
        cover.update(decoy)
    assert F(len(cover),32)==min(1,m*f)
    lo = p*none
    called = 1-(1-p)*none
    assert max(0,p-n*f)<=lo<=middle<=p<=called
    assert f<=1-(1-f)**m<=min(1,m*f)
    return dict(correct_independent=[float(x) for x in (lo,middle,p)],
                mixed_call=float(called),conditional_precision=[float(x/called) for x in (lo,middle,p)],
                correct_arbitrary=[float(max(0,p-n*f)),float(p)],
                null_independent=float(1-(1-f)**m),null_arbitrary=[float(f),float(min(1,m*f))])


if __name__=='__main__':
    data = json.loads((R/'pilot.json').read_text())
    out = {k:{m:bounds(F(x['p'],32),F(x['q'],32),m) for m in (2,10,100,1000)}
           for k,x in data.items()}
    save(R/'envelope.json',out)
    for k,v in out.items():
        print(k,v[100])
