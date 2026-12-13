"""W585. Run with python3 -B from repository root."""
import hashlib
import itertools
import json
from pathlib import Path
import random
import sys
import time

sys.path[:0] = ['scripts/work/W372','scripts/work/W556']
from samples import audit_books
from guide import load, L, NAMES
from solver import ALPHABET as ABC

OUT = Path('results/work/W585')
DIGITS = (1,4,2,8,5,7)
ORDERS = [DIGITS] + sorted(set(itertools.permutations(DIGITS)) - {DIGITS})
GOOD = [int(x.isalpha() or x == ' ') for x in ABC]
INV = {d:pow(d,-1,83) for d in DIGITS}
HEAD = 66
T = max(L)-1


def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W585|{arm}|{i}'.encode()).digest(),'big'))


def shuffled(packet,arm,i):
    gen = rng(arm,i)
    out = []
    for row in packet:
        while True:
            x = list(row)
            gen.shuffle(x)
            if x[0]!=HEAD and all(a!=b for a,b in zip(x,x[1:])):
                out.append(x)
                break
    return out


def forward(row,order,b):
    # Recover the whole wire as the low radix-83 digits of one integer.
    z = sum((p*order[t%6]+b*t)*83**t for t,p in enumerate(row))
    wire = []
    for _ in row:
        z,c = divmod(z,83)
        wire.append(c)
    return wire,z


def inverse(row,order,b):
    h = 0
    out = []
    for t,c in enumerate(row):
        d = order[t%6]
        p = ((c-h-b*t)*INV[d])%83
        out.append(p)
        h = (p*d+h+b*t)//83
    assert forward(out,order,b)==(list(row),h)
    return out


def verify(books):
    # Cache only identical transition tables, never combine prefixes of different orders.
    seen = set()
    edges = [0,0]
    for b in (0,1):
        for order in ORDERS:
            states = {0}
            for t in range(T):
                d = order[t%6]
                following = set()
                for h in states:
                    k = (d,h+b*t)
                    if k not in seen:
                        seen.add(k)
                        direct = {}
                        for p in range(83):
                            q,c = divmod(d*p+k[1],83)
                            assert c not in direct
                            direct[c] = p,q
                        for c in range(83):
                            p = (c-k[1])*INV[d]%83
                            assert direct[c]==(p,(p*d+k[1])//83)
                    edges[b] += 83
                    # Successive p increase z by d<83, so no quotient is skipped.
                    following.update(range((h+b*t)//83,1+(82*d+h+b*t)//83))
                states = following
    checks = []
    for b in (0,1):
        for name,row in [('all',list(range(83)))]+[(k,list(v[1][:T])) for k,v in books.items()]:
            wire,_ = forward(row,DIGITS,b)
            assert inverse(wire,DIGITS,b)==row
            spans = []
            for t in range(len(row)):
                damaged = wire.copy()
                damaged[t] = (damaged[t]+1)%83
                alt = inverse(damaged,DIGITS,b)
                diff = [i for i,(a,c) in enumerate(zip(alt,row)) if a!=c]
                assert diff[0]==t
                spans.append(diff[-1]-t+1)
            checks.append([b,name,len(row),max(spans)])
    return dict(edges=edges,unique_tables=len(seen),corruptions=checks)


def plant(books,i):
    lang,b = ('EN','FI')[i//2%2],i%2
    src = books[lang][i+1]
    gen = rng('plant',i)
    packet = []
    for n in L:
        h = 0
        row,plain = [],[]
        for p in src[gen.randrange(len(src)//2):]:
            t = len(row)
            q,c = divmod(DIGITS[t%6]*p+h+b*t,83)
            if c!=(row[-1] if row else HEAD):
                h = q
                plain.append(p)
                row.append(c)
                if len(row)==n-1:
                    break
        assert len(row)==n-1 and inverse(row,DIGITS,b)==plain
        packet.append(row)
    return packet


def table():
    # Carry <= 9 by induction: (8*82+9+134)//83=9.
    return {d:tuple(((x*INV[d]%83*d-x)//83,GOOD[x*INV[d]%83])
                     for x in range(-143,83)) for d in DIGITS}


LOOK = table()


def score(packet,order,b):
    # x=c-h-b*t, index shifted by 143. Table returns (d*p-x)/83.
    cycle = [LOOK[d] for d in order]*23
    best = 0
    for row in packet:
        run = h = 0
        for t,c in enumerate(row):
            h,ok = cycle[t][143+c-h-b*t]
            run = (run+1)*ok
            if run>best:
                best = run
    return best


def menu(packet,orders=ORDERS):
    return [[score(packet,o,b) for b in (0,1)] for o in orders]


def text(packet,order,b):
    rows = [''.join(ABC[p] for p in inverse(row,order,b)) for row in packet]
    return dict(order=''.join(map(str,order)),b=b,rows=rows)


def evaluate(packet,arm,full=False):
    base = menu(packet)
    best = max(base[0])
    p = sum(max(v)>=best for v in base)/720
    draws = []
    overall = []
    digests = []
    for i in range(199):
        rows = shuffled(packet,arm,i)
        m = menu(rows,ORDERS if full else [DIGITS])
        draws.append(m[0])
        overall.append(max(map(max,m)))
        digests.append(hashlib.sha256(bytes(itertools.chain.from_iterable(m))).hexdigest())
    q = (1+sum(max(v)>=best for v in draws))/200
    stats = dict(best=best,p=p,q=q,hit=min(p,q)<=.025 and max(p,q)<=.05)
    if full:
        k = max(range(1,720),key=lambda j:max(base[j]))
        j = max(range(199),key=lambda j:max(draws[j]))
        r = overall.index(max(overall))
        fullnull = shuffled(packet,arm,r)
        m = menu(fullnull)
        w = max(range(720),key=lambda j:max(m[j]))
        stats.update(orders=base,N1=draws,overall=overall,digests=digests,
                     global_tail=(1+sum(x>=max(map(max,base)) for x in overall))/200,
                     printed=[text(packet,DIGITS,b) for b in (0,1)],
                     digit_null=text(packet,ORDERS[k],base[k].index(max(base[k]))),
                     N1_null=text(shuffled(packet,arm,j),DIGITS,draws[j].index(max(draws[j]))),
                     global_null=text(fullnull,ORDERS[w],m[w].index(max(m[w]))),
                     selected=[k,j,r,w])
    return stats


def main():
    start = time.monotonic()
    books = audit_books()
    result = verify(books)
    print(result,flush=True)
    packet = [r[1:] for r in load().values()]
    assert all(v[0]==HEAD for v in load().values())
    for arm in ['plant','negative']:
        result[arm] = [evaluate(plant(books,i) if arm=='plant' else shuffled(packet,arm,i),
                                f'{arm}-{i}') for i in range(24)]
        print(arm,sum(v['hit'] for v in result[arm]),flush=True)
    result['eye'] = evaluate(packet,'E',True)
    result['seconds'] = time.monotonic()-start
    (OUT/'trial.json').write_text(json.dumps(result,ensure_ascii=False)+'\n')
    print(result['seconds'])


if __name__=='__main__':
    main()
