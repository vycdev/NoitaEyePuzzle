"""Independent replay on the CSV chart, using relative carry span enumeration."""
from itertools import product
import json
from time import monotonic
import subprocess
from replay import ABC, OUT, ORDERS, read, gen, books

BANK = sorted(ABC.index(c) for c in ABC[:30]+".,:;!?'\"()-")
assert len(set(BANK))==41


def submit(jobs):
    args = [' '.join(map(str,BANK))]
    for packet,groups in jobs:
        args.append(f'{len(packet)} {len(packet[0])} {len(groups)}')
        args.extend(' '.join(map(str,row)) for row in packet)
        for key,segments in groups:
            args.append(f'{key} {len(segments)}')
            args.extend(' '.join(map(str,s)) for s in segments)
    output = subprocess.check_output(['generated/work_W585/interval_check'],
                                     input='\n'.join(args)+'\n',text=True)
    return [list(map(int,r.split())) for r in output.splitlines()]


def enumerate_two(rows,width):
    # For every possible initial carry per panel, enumerate legal rank pairs.
    both = None
    singles = None
    for a,b in rows:
        possible = set()
        for h in range(width+1):
            for p in BANK:
                u = (a-h-p)%83
                carry = (u+p+h)//83
                for q in BANK:
                    possible.add((u,(b-carry-4*q)%83))
        first = {x for x,y in possible}
        singles = first if singles is None else singles & first
        both = possible if both is None else both & possible
    return 2 if both else int(bool(singles))


def controls():
    seq = []
    want = []
    for i in range(72):
        g = gen('verify-interval',i)
        n,width = 2+i%8,i//8
        packet = [[g.randrange(83),g.randrange(83)] for _ in range(n)]
        want.append([enumerate_two(packet,width)])
        seq.append((packet,[('142857',[(width,0,1)])]))
    assert submit(seq)==want
    texts = list(books())
    seq = []
    for i in range(12):
        packet = []
        g = gen('verify-plant',i)
        additions = [g.randrange(-2000,2000) for _ in range(97)]
        order = ORDERS[i*37]
        for j in range(9):
            h = i+g.randrange(9)
            src = iter(texts[i%2][i+j])
            row = []
            for t,u in enumerate(additions):
                while True:
                    p = next(src)
                    q,c = divmod(int(order[t%6])*p+u+h,83)
                    if c!=(row[-1] if row else 66):
                        break
                row.append(c)
                h = q
            packet.append(row)
        seq.append((packet,[(order,[(8,0,96)])]))
    assert submit(seq)==[[97]]*12
    return [sum(x==[k] for x in want) for k in range(3)]


def main():
    start = monotonic()
    toy = controls()
    observed = json.loads((OUT/'boxes.json').read_text())['values']
    assert len(observed)==720
    rows = [r[:97] for r in read()[2]]
    # Largest difference between two next carries over all incoming
    # differences and all choices of the reference residue before division.
    span = 0
    bounds = []
    for _ in range(97):
        bounds.append({d:max((z+d*delta+span)//83 for z in range(83)
                             for delta in range(-82,83)) for d in (1,4,2,8,5,7)})
        span = max(bounds[-1].values())
    assert span==8
    groups = []
    want = []
    for order,row in zip(sorted(ORDERS),observed):
        assert row[2]==97
        a = 0
        parts = []
        ends = []
        for b in row[3:]+[97]:
            if b==97 and a==97:
                break
            assert a<=b<=97
            width = 0 if a==0 else bounds[a-1][int(order[(a-1)%6])]
            # Use the same or a tighter span than the original universal 8.
            assert width==(0 if not a else (82*int(order[(a-1)%6])+90)//83)
            parts.append((width,a,min(b,96)))
            ends.append(b)
            a = b+1
        groups.append((order,parts))
        want.append(ends)
    actual = submit([(rows,groups)])
    assert actual==want
    result = dict(seconds=monotonic()-start,tiny=toy,legal=12,
                  charged=sum(x<97 for row in actual for x in row),
                  suffixes=sum(x==97 for row in actual for x in row))
    print(result)
    (OUT/'interval_check.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
