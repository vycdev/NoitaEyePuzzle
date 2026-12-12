"""Finite witness of equal short distributions at different entropy rates."""
from itertools import product
from collections import Counter
import math
from sample import save


def check(q,lag):
    total = Counter()
    matches = 0
    for word in product(range(q),repeat=lag):
        for x in range(q):
            mass = 1+15*q*(word[0]==x)
            total[word[1:]+(x,)] += mass
            matches += mass*(word[0]==x)
    assert len(total)==q**lag and set(total.values())=={16*q}
    assert matches==q**lag*(15*q+1)>q**lag*16
    return q**(lag+1)


if __name__=='__main__':
    out = {}
    for q in (2,4,8,16,32):
        p = (15*q+1)/(16*q)
        h = -p*math.log2(p)+(1-p)*math.log2(16*q)
        out[q] = dict(rate=h,gap=math.log2(q)-h,match=p)
    assert out[4]['gap']>=1
    print(out)
    save('lag',dict(transitions=sum(check(q,l) for q in (2,4) for l in range(1,5)),rows=out))
