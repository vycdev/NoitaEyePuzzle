"""Common-addition-free certificates, no schedule selected."""
from collections import Counter
import hashlib
from itertools import product
import json
from time import monotonic
import subprocess
from trial import ABC, OUT, DIGITS, ORDERS, load, audit_books, rng
from projection import BANKS

GROUPS = [i for i in range(512) if bin(i).count('1') in (2,3)]


def splits(mask):
    if mask==0:
        yield ()
        return
    first = mask&-mask
    for i,g in enumerate(GROUPS):
        if g&first and g&mask==g:
            for tail in splits(mask^g):
                yield (i,*tail)


PARTS = list(splits(511))
assert len(PARTS)==1540
THREE = [s for s in PARTS if len(s)==3]
FOUR = [s for s in PARTS if len(s)==4]


def pack(values):
    return max(max(values[a]+values[b]+values[c] for a,b,c in THREE),
               max(values[a]+values[b]+values[c]+values[d] for a,b,c,d in FOUR))


def solve(jobs):
    args = [' '.join(str(int(x in k)) for x in ABC) for k in BANKS.values()]
    for rows,order in jobs:
        args.append(f'{len(rows)} {int(bool(order))}')
        args.extend(' '.join(map(str,[len(row),*row])) for row in rows)
        if order:
            args.append(' '.join(map(str,order)))
    raw = subprocess.check_output(['generated/work_W585/differences'],
                                  input='\n'.join(args)+'\n',text=True)
    return [list(map(int,line.split())) for line in raw.splitlines()]


def tiny(rows):
    # All 83^2 common additions, each group independent; printed first digits 1 and 4.
    v = [100]*12
    for x,y in product(range(83),repeat=2):
        names = []
        for row in rows:
            p = (row[0]-x)%83
            h = (p+x)//83
            s = ABC[p]
            if len(row)>1:
                s += ABC[(row[1]-h-y)*21%83]
            names.append(s)
        for i,m in enumerate([3,5,6,7]):
            for k,bank in enumerate(BANKS.values()):
                cost = sum(c not in bank for j,w in enumerate(names) if m>>j&1 for c in w)
                v[i*3+k] = min(v[i*3+k],cost)
    return v


def positive(books,i):
    g = rng('common',i)
    u = [g.randrange(-100000,100001) for _ in range(135)]
    rows = []
    for j,n in enumerate([97,101,116,100,135,122,117,118,112]):
        src = books['FI' if i%2 else 'EN'][i+j+1]
        h = 0
        row = []
        for p in src:
            t = len(row)
            q,c = divmod(p*DIGITS[t%6]+u[t]+h,83)
            if c!=(row[-1] if row else 66):
                h = q
                row.append(c)
                if len(row)==n:
                    break
        assert len(row)==n
        rows.append(row)
    return rows


def controls():
    small = []
    for i in range(12):
        g = rng('tiny-shifts',i)
        small.append(([[g.randrange(83) for _ in range(n)] for n in (2,2,1+i%2)],None))
    assert solve(small)==[tiny(x) for x,_ in small]
    books = audit_books()
    plants = solve([(positive(books,i),None) for i in range(8)])
    assert plants==[[0]*360]*8
    print('12 tiny and eight full-size controls agree',flush=True)


def summarize(blocks):
    assert len(blocks)==30 and all(len(r)==360 for r in blocks)
    out = []
    for k in range(3):
        scores = [pack(row[k::3]) for row in blocks]
        minima = [min(blocks[0][i*3+k] for i,m in enumerate(GROUPS)
                      if bin(m).count('1')==n) for n in (2,3)]
        out.append([scores[0],sum(scores[1:7]),sum(scores[7:]),*minima])
    return out


def main():
    start = monotonic()
    controls()
    rows = [r[1:] for r in load().values()]
    by_order = []
    digest = hashlib.sha256()
    for i in range(0,720,8):
        batch = solve([(rows,o) for o in ORDERS[i:i+8]])
        digest.update(json.dumps(batch).encode())
        for j in range(0,240,30):
            by_order.append(summarize(batch[j:j+30]))
        if i%80==0:
            print(i+8,monotonic()-start,by_order[0],flush=True)
    assert len(by_order)==720
    rec = dict(seconds=monotonic()-start,controls=[12,8],groups=GROUPS,partitions=len(PARTS),
               raw_hash=digest.hexdigest(),values=by_order)
    for k,bank in enumerate(BANKS):
        values = [max(r[k][:3]) for r in by_order]
        rec[bank] = dict(printed=by_order[0][k],minimum=min(values),
                         nonzero=sum(x>0 for x in values),max_bound=max(values))
        print(bank,rec[bank])
    (OUT/'differences.json').write_text(json.dumps(rec)+'\n')


if __name__=='__main__':
    main()
