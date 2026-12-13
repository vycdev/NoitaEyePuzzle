"""Check necessary conditions without assigning ranks to observed labels."""
import json
from time import monotonic
import subprocess
from collections import Counter
from trial import ABC, OUT, ORDERS, DIGITS, load, plant, audit_books, rng
from projection import BANKS


def pack(flags):
    lower = [0]*512
    for s in range(1,512):
        lower[s] = int(bool(flags[s-1]))
        mask = (s-1)&s
        while mask:
            lower[s] = max(lower[s],lower[mask]+lower[s^mask])
            mask = (mask-1)&s
    return lower[-1]


def main():
    start = monotonic()
    books = audit_books()
    jobs = []
    for i in range(24):
        chart = list(range(83))
        rng('propagate',i).shuffle(chart)
        jobs.append((i%2,[[chart[c] for c in r] for r in plant(books,i)]))
    jobs.append((-1,[v[1:] for v in load().values()]))
    raw = [' '.join(str(int(x in k)) for x in ABC) for k in BANKS.values()]
    for b,packet in jobs:
        raw.append(str(b))
        for row in packet:
            raw.append(' '.join(map(str,[len(row),*row])))
    output = subprocess.check_output(['generated/work_W585/domains'],input='\n'.join(raw)+'\n',text=True)
    records = [list(map(int,s.split())) for s in output.splitlines()]
    assert len(records)==84 and records[:72]==[[0]]*72
    result = dict(controls=72,hall_graphs=512)
    for i in range(6):
        orders,groups = records[72+2*i:74+2*i]
        assert len(orders)==720 and len(groups)==511
        assert orders[sorted(ORDERS).index(DIGITS)]==groups[-1]
        # Removing panels cannot turn a non-contradiction into a contradiction.
        for m,v in enumerate(groups,1):
            if not v:
                assert all(not groups[(m^(1<<j))-1] for j in range(9)
                           if m&(1<<j) and m!=(1<<j))
        key = list(BANKS)[i%3]+str(i//3)
        info = dict(printed=groups[-1],order_counts=dict(Counter(orders)),
                    triples=dict(Counter(v for m,v in enumerate(groups,1) if bin(m).count('1')==3)),
                    lower=pack(groups))
        print(key,info)
        result[key] = dict(info,orders=''.join(map(str,orders)),groups=''.join(map(str,groups)))
    result['seconds'] = monotonic()-start
    (OUT/'domains.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
