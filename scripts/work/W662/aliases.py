"""Known suffix equivalence by annihilators in Z/82."""
import math
import time
from collections import Counter
from draws import *


def classes(rows,a,b):
    # r determines b differences, w and singleton carries determine a differences.
    g = math.gcd(82,*(x for row in rows for x in row[:len(row)//2*2:2]))
    w = [s-b*r for row in rows for r,s in zip(row[::2],row[1::2])]
    t = [row[-2] for row in rows if len(row)>1 and len(row)%2]
    h = math.gcd(82,*w)
    k = math.gcd(h,*t)
    return 82//g,82//h,82//k


def predicted(rows,a,b,ignore=False):
    m,n,q = classes(rows,a,b)
    return [(x,y) for x,y in running.PAIRS if (b-y)%m==0 and (a-x)%(n if ignore else q)==0]


def check(rows,a,b):
    plain = [running.restore(row,(a,b)) for row in rows]
    wire = emit([[0]+p for p in plain],(a,b,0))
    assert running.ranks(wire)==rows
    table = {p:audit.invert(wire,(*p,0)) for p in running.PAIRS}
    for drop in (False,True):
        def equal(pair):
            return all(row[1:1+len(x)-int(drop and len(x)%2)]==x[:len(x)-int(drop and len(x)%2)]
                       for row,x in zip(table[pair],plain))
        assert predicted(rows,a,b,drop)==[p for p in table if equal(p)]
    return samples.full(wire)


def main():
    start = time.process_time()
    cases = generate(samples.load_books(),'development',False)
    hist = Counter()
    for c in cases:
        for a,b in running.PAIRS:
            rows = [running.mix(row[1:],(a,b)) for row in c['plain']]
            full = check(rows,a,b)
            k = next((i for i in range(1,49)
                      if len(predicted([r[:2*i] for r in rows],a,b))==1),None)
            hist[str((full,k))]+=1
    # Keep r and s-br at multiples of the requested divisor.
    # Place the witness for r on an even suffix, or directly before a singleton.
    examples = []
    for r in [0,41,1]:
        for w in [0,41,1]:
            for tail in (False,True):
                for b in (1,2):
                    rows = [[0]*(n-1) for n in LENGTHS]
                    rows[2][:2] = [r,(b*r+w)%82]
                    if tail:
                        rows[0][-3:-1] = rows[2][:2]
                    full = check(rows,1,b)
                    examples.append(dict(r=r,w=w,b=b,tail=tail,full=full,
                                         before=len(predicted(rows,1,b,True)),
                                         after=len(predicted(rows,1,b))))
    print(hist,Counter((e['full'],e['before'],e['after']) for e in examples))
    write(OUT/'aliases.json',dict(hist=dict(hist),examples=examples,cpu=time.process_time()-start))


if __name__=='__main__':
    main()
