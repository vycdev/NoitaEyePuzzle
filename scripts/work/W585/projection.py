"""Family bounds without recovering paths. Run build.sh projection reverse first."""
import itertools as it
import json
from pathlib import Path
import subprocess
from time import monotonic
from trial import ABC, OUT, GOOD, DIGITS, ORDERS, load, rng, inverse, plant, audit_books

BANKS = {'HEAD':ABC[:30], 'punct':ABC[:30]+".,:;!?'\"()-",
         'letters':''.join(x for x,ok in zip(ABC,GOOD) if ok)}
MODES = [(6,0),(6,1),(9,0),(9,1),(9,2)]
GROUPS = list(it.combinations(range(9),3))
SINGLES = list(it.combinations(range(9),1))


def run(binary,jobs):
    data = []
    for rows,bank,d,b in jobs:
        values = [len(rows),d,b]+[int(x in bank) for x in ABC]
        for row in rows:
            values += [len(row),*row]
        data.append(' '.join(map(str,values)))
    v = subprocess.check_output(['generated/work_W585/'+binary],
                                input='\n'.join(data)+'\n',text=True)
    costs = list(map(int,v.split()))
    assert len(costs)==len(data)
    return costs


def partitions(seq):
    if not seq:
        yield []
        return
    for j,k in it.combinations(seq[1:],2):
        for rest in partitions([i for i in seq[1:] if i!=j and i!=k]):
            yield [(seq[0],j,k)]+rest


def tiny():
    jobs = []
    wanted = []
    for i in range(45):
        g = rng('tiny',i)
        n = 1+i%3
        d,b = MODES[i%5]
        bank = list(BANKS.values())[i//3%3]
        rows = [[g.randrange(83) for _ in range(g.randrange(1,4))] for _ in range(n)]
        jobs.append((rows,bank,d,b))
        opts = list(it.product(DIGITS if d==6 else range(1,10),[b] if b!=2 else [0,1]))
        best = 99
        for seq in it.product(opts,repeat=max(map(len,rows))):
            cost = 0
            for row in rows:
                h = 0
                for t,c in enumerate(row):
                    a,r = seq[t]
                    p = (c-h-t*r)*pow(a,-1,83)%83
                    cost += ABC[p] not in bank
                    h = (p*a+t*r+h)//83
            best = min(cost,best)
        wanted.append(best)
    return jobs,wanted


def main():
    start = monotonic()
    jobs,wanted = tiny()
    books = audit_books()
    for i in range(4):
        packet = plant(books,i)
        for group in [(0,1,2),(3,4,5),(6,7,8)]:
            for d,b in MODES:
                if b==i%2 or b==2:
                    jobs.append(([packet[j] for j in group],BANKS['HEAD'],d,b))
                    wanted.append(0)
    rows = [r[1:] for r in load().values()]
    for bank in BANKS.values():
        for d,b in MODES:
            for group in GROUPS+SINGLES:
                jobs.append(([rows[j] for j in group],bank,d,b))
    times = {}
    for method in ('projection','reverse'):
        t0 = monotonic()
        v = run(method,jobs)
        assert v[:len(wanted)]==wanted
        if method=='projection':
            cost = v
        else:
            assert v==cost
        times[method] = monotonic()-t0
    splits = list(partitions(list(range(9))))
    assert len(splits)==280
    out = {'seconds':times,'controls':len(wanted),'partitions':len(splits)}
    reader = iter(cost[len(wanted):])
    for name,bank in BANKS.items():
        fixed = []
        for order in ORDERS:
            fixed.append([sum(ABC[p] not in bank for row in rows for p in inverse(row,order,b))
                          for b in (0,1)])
        rec = {'printed':fixed[0], 'all_min':[min(x) for x in zip(*fixed)],'modes':[]}
        for d,b in MODES:
            triple = {g:next(reader) for g in GROUPS}
            independent = [next(reader) for _ in SINGLES]
            bound = max(sum(triple[g] for g in split) for split in splits)
            assert bound>=sum(independent)
            if b!=2:
                assert bound<=rec['all_min'][b]
            rec['modes'].append(dict(d=d,b=b,single=independent,triple=list(triple.values()),
                                     smallest=min(triple.values()),bound=bound))
        out[name] = rec
        print(name,rec['printed'],rec['all_min'],
              [(sum(m['single']),m['smallest'],m['bound']) for m in rec['modes']])
    assert next(reader,None) is None
    out['total_seconds'] = monotonic()-start
    (OUT/'projection.json').write_text(json.dumps(out)+'\n')


if __name__=='__main__':
    main()
