"""Disjoint contradictions under arbitrary common additions."""
from itertools import product
import json
import subprocess
from time import monotonic
from differences import positive
from trial import ABC, OUT, DIGITS, ORDERS, load, audit_books, rng
from projection import BANKS

BANK = BANKS['punct']


def run(jobs):
    args = [' '.join(str(int(x in BANK)) for x in ABC)]
    for rows,size,all_ in jobs:
        args.append(f'{len(rows)} {size} {all_}')
        args.extend(' '.join(map(str,row[:size])) for row in rows)
    raw = subprocess.check_output(['generated/work_W585/boxes'],
                                  input='\n'.join(args)+'\n',text=True)
    return [list(map(int,line.split())) for line in raw.splitlines()]


def brute(rows):
    for x,y in product(range(83),repeat=2):
        for a,b in rows:
            p = (a-x)%83
            h = (p+x)//83
            if ABC[p] not in BANK or ABC[(b-h-y)*21%83] not in BANK:
                break
        else:
            return True
    return False


def main():
    start = monotonic()
    small = []
    for i in range(60):
        g = rng('boxes',i)
        small.append(([[g.randrange(83),g.randrange(83)] for j in range(2+i%8)],2,0))
    truth = [brute(rows) for rows,_,_ in small]
    assert 0<sum(truth)<len(truth)
    assert truth==[len(v)==3 and v[2]==2 for v in run(small)]
    books = audit_books()
    plants = run([(positive(books,i),97,0) for i in range(8)])
    assert all(len(v)==3 and v[2]==97 for v in plants)
    rows = [r[1:] for r in load().values()]
    scores = run([(rows,97,1)])
    assert len(scores)==720
    report = dict(controls=plants,tiny_possible=sum(truth),values=scores,
                  printed=scores[sorted(ORDERS).index(DIGITS)],
                  caps=sum(v[2]<97 for v in scores),minimum=min(len(v)-3 for v in scores),
                  maximum=max(len(v)-3 for v in scores),peak=max(max(v[:2]) for v in scores),
                  seconds=monotonic()-start)
    print({k:v for k,v in report.items() if k!='values'})
    (OUT/'boxes.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
