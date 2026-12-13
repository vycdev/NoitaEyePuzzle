"""One-sided rank naming bounds for the carry model."""
from collections import Counter
import hashlib
from itertools import combinations
import json
import subprocess
from time import monotonic
from projection import BANKS
from trial import ABC, OUT, DIGITS, ORDERS, load, plant, audit_books, rng, inverse


def solve(jobs):
    raw = [' '.join(str(int(x in k)) for x in ABC) for k in BANKS.values()]
    for b,packet in jobs:
        raw.append(str(b))
        for row in packet:
            raw.append(' '.join(map(str,[len(row),*row])))
    output = subprocess.check_output(['generated/work_W585/naming'],input='\n'.join(raw)+'\n',text=True)
    return [list(map(int,s.split())) for s in output.splitlines()]


def unnamed(rows,b,order,size,triples):
    counts = [Counter(inverse(r,order,b)) for r in rows]
    def cost(group):
        v = sum(group,Counter())
        return sum(v.values())-sum(n for _,n in v.most_common(size))
    return min(cost(group) for group in combinations(counts,3)) if triples else cost(counts)


def main():
    start = monotonic()
    books = audit_books()
    jobs = []
    for i in range(8):
        v = plant(books,i)
        chart = list(range(83))
        rng('names',i).shuffle(chart)
        jobs.extend([(i%2,v),(i%2,[[chart[c] for c in r] for r in v])])
    controls = solve(jobs)
    assert len(controls)==48
    for j,c in enumerate(controls):
        assert c[1:]==[0]*5
        if j//3%2==0:
            assert c[0]==0
    data = [v[1:] for v in load().values()]
    result = solve([(-1,data)])
    assert len(result)==6*721
    out = {'toy':60,'controls':len(controls),'hash':hashlib.sha256(json.dumps(result).encode()).hexdigest()}
    for b in (0,1):
        for k,(label,bank) in enumerate(BANKS.items()):
            i = (3*b+k)*721
            v = result[i:i+720]
            tri = result[i+720]
            for order,val in zip(sorted(ORDERS),v):
                assert val[0]==unnamed(data,b,order,len(bank),False)
            assert tri[0]==unnamed(data,b,DIGITS,len(bank),True)
            key = label+str(b)
            out[key] = dict(printed=v[sorted(ORDERS).index(DIGITS)],triple=tri,
                            all_min=list(map(min,zip(*v))),
                            nonzero=[sum(x>0 for x in y) for y in zip(*v)])
            print(key,out[key])
    out['seconds'] = monotonic()-start
    (OUT/'naming.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
