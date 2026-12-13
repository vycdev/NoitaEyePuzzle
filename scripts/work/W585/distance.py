"""Minimum transcription edits and exhaustive one-cell sensitivity."""
from collections import Counter
import hashlib
from itertools import product
import json
import subprocess
from time import monotonic
from extended import PAT
from projection import BANKS
from trial import ABC, OUT, DIGITS, ORDERS, INV, load, rng, inverse, audit_books, plant


def costs(rows):
    jobs = [' '.join(str(int(x in k)) for x in ABC) for k in BANKS.values()]
    for row,w,full in rows:
        jobs.append(' '.join(map(str,[len(row),w,full,*row])))
    raw = subprocess.check_output(['generated/work_W585/distance'],
                                  input='\n'.join(jobs)+'\n',text=True)
    parsed = [list(map(int,s.split())) for s in raw.splitlines()]
    assert len(parsed)==sum(1440 if f else 2 for _,_,f in rows)
    return parsed


def controls():
    small = []
    want = []
    for i in range(12):
        g = rng('distance',i)
        row = [g.randrange(83),g.randrange(83)]
        small.append((row,1,0))
        for b in (0,1):
            values = [3]*6
            for p,q in product(range(83),repeat=2):
                count = int(row[0]!=p)+int(row[1]!=(4*q+b)%83)
                for k,bank in enumerate(BANKS.values()):
                    if ABC[p] in bank and ABC[q] in bank:
                        values[2*k] = min(count,values[2*k])
                    if ABC[p] in bank or ABC[q] in bank:
                        values[2*k+1] = min(count,values[2*k+1])
            want.append(values)
    assert costs(small)==want
    books = audit_books()
    for i in range(4):
        packet = plant(books,i)
        for row in packet:
            damaged = row.copy()
            damaged[0] = ABC.index('#')
            assert row[0]<30 and not any(ABC[damaged[0]] in k for k in BANKS.values())
            v = costs([(row,40,0),(damaged,40,0)])
            assert v[i%2]==[0]*6 and v[2+i%2]==[1,0]*3
    return dict(two_cells=len(want),legal=36,damaged=36)


def sensitivity(row,b):
    original = inverse(row,DIGITS,b)
    carry = [0]
    for t,p in enumerate(original):
        carry.append((p*DIGITS[t%6]+carry[-1]+b*t)//83)
    base = ''.join(ABC[p] for p in original)
    spans = Counter()
    best = [0,0]
    minimum = [len(row)]*3
    for s,observed in enumerate(row):
        for c in range(83):
            if c==observed:
                continue
            h = carry[s]
            changed = []
            for t in range(s,len(row)):
                d = DIGITS[t%6]
                x = c if t==s else row[t]
                p = (x-b*t-h)*INV[d]%83
                h,y = divmod(d*p+h+b*t,83)
                assert y==x and p!=original[t]
                changed.append(ABC[p])
                if h==carry[t+1]:
                    break
            v = base[:s]+''.join(changed)+base[t+1:]
            spans[len(changed)] += 1
            for j,pat in enumerate(PAT):
                best[j] = max(best[j],max(map(len,pat.findall(v)),default=0))
            for j,bank in enumerate(BANKS.values()):
                minimum[j] = min(minimum[j],sum(x not in bank for x in v))
    assert sum(spans.values())==82*len(row)
    return dict(spans=sorted(spans.items()),longest=best,exceptions=minimum)


def trace(row):
    plain = inverse(row,DIGITS,1)
    h = 0
    detail = []
    for t,p in enumerate(plain):
        d = DIGITS[t%6]
        detail.append([t,row[t],d,h,ABC[p]])
        h = (p*d+h+t)//83
    variants = []
    for h in range(10):
        string = ''
        for t in range(51,81):
            d = DIGITS[t%6]
            q,p = next((q,(row[t]+83*q-t-h)//d) for q in range(10)
                       if 0<=row[t]+83*q-t-h<83*d and (row[t]+83*q-t-h)%d==0)
            h = q
            string += ABC[p]
        variants.append(string)
    assert variants[detail[51][3]]==''.join(ABC[p] for p in plain[51:81])
    return dict(trace=detail[51:82],alternates=variants)


def ablations(packet,b):
    stats = []
    for omit in ('carry','digit'):
        out = []
        for row in packet:
            h = 0
            s = ''
            for t,c in enumerate(row):
                d = DIGITS[t%6] if omit=='carry' else 1
                p = (c-b*t-h)*INV[d]%83
                h = 0 if omit=='carry' else (p+h+b*t)//83
                s += ABC[p]
            out.append(s)
        stats.append([omit,max(map(len,PAT[0].findall('|'.join(out)))),out[0][64:81]])
    return stats


def main():
    start = monotonic()
    report = controls()
    print(report,flush=True)
    packet = [r[1:] for r in load().values()]
    report['sensitivity'] = [[sensitivity(row,b) for row in packet] for b in (0,1)]
    report['trace'] = trace(packet[0])
    report['ablations'] = [ablations(packet,b) for b in (0,1)]
    v = costs([(row,40,1) for row in packet])
    idx = sorted(ORDERS).index(DIGITS)
    out = []
    for b in (0,1):
        for k in range(6):
            by_order = [[v[1440*i+720*b+j][k] for i in range(9)] for j in range(720)]
            a = by_order[idx]
            if k%2==0:
                for i,c in enumerate(a):
                    assert (c>1)==(report['sensitivity'][b][i]['exceptions'][k//2]>0)
            out.append(dict(b=b,bank=list(BANKS)[k//2],w=40 if k%2 else 'full',
                            printed=a,all_min=min(map(sum,by_order)),
                            three_min=min(sum(sorted(x)[:3]) for x in by_order),
                            single_min=min(map(min,by_order))))
    report['distances'] = out
    report['hash'] = hashlib.sha256(json.dumps(v).encode()).hexdigest()
    report['seconds'] = monotonic()-start
    (OUT/'distance.json').write_text(json.dumps(report,ensure_ascii=False)+'\n')
    print(report['seconds'])


if __name__=='__main__':
    main()
