"""Successor constraints for C and changing faces. W676."""
from itertools import combinations
from collections import defaultdict
from time import perf_counter
from random import Random
import json
from programs import draw_source, OUT
from replay import csv_rows, slots
from schedules import ORIGINS
from ranks import forward, inverse
from faces import pairs


def packing(sets):
    # All masks nonempty. Ignore duplicates, which can never be disjoint.
    masks = sorted(sets,key=lambda m:(bin(m).count('1'),m))
    best = []
    def visit(path,left):
        nonlocal best
        if len(path)>len(best):
            best = path
        for i,m in enumerate(left):
            if len(path)+len(left)-i <= len(best):
                break
            visit(path+[m],[x for x in left[i+1:] if not (x&m)])
    visit([],masks)
    return best


def gaps(rows,bits):
    group = defaultdict(dict)
    by_bit = defaultdict(dict)
    for m,row in enumerate(rows):
        last = {}
        for j,y in enumerate(row):
            if y in last:
                i = last[y]
                mask = sum(1<<int(x) for x in set(row[i+1:j]))
                group[y].setdefault(mask,[m,i,j])
                by_bit[y,bits[m][i]].setdefault(mask,[m,i,j])
            last[y] = j
    return group, by_bit


def analyze(rows,bits):
    group,by_bit = gaps(rows,bits)
    empty = next((v[0] for v in group.values() if 0 in v),None)
    pack = []
    for v in group.values():
        witness = packing(set(v)-{0})
        if len(witness)>len(pack):
            pack = [v[x] for x in witness]
    # Prefer a nontrivial bit witness even if empty gaps are present.
    failures = []
    for v in by_bit.values():
        overlap = -1
        pending = []
        for mask,site in v.items():
            if mask and mask&overlap != overlap:
                pending.append(site)
                overlap &= mask
                if not overlap:
                    failures.append(pending)
                    break
    return dict(empty=empty,disjoint=pack,bit=min(failures,key=len,default=None))


def verify(witnesses,rows,z):
    for kind,events in witnesses.items():
        if not events:
            continue
        if kind=='empty':
            events = [events]
        symbols = set()
        values = set()
        sets = []
        for m,i,j in events:
            assert 0<=i<j<len(rows[m])
            symbols.update([rows[m][i],rows[m][j]])
            values.add(int(2*(z[m][i]*4.656612875e-10)))
            interior = set(rows[m][i+1:j])
            assert rows[m][i] not in interior
            sets.append(interior)
        assert len(symbols)==1
        if kind=='bit':
            assert len(values)==1 and not set.intersection(*sets)
        if kind=='empty':
            assert sets==[set()]
        if kind=='disjoint':
            assert all(sets) and sum(map(len,sets))==len(set.union(*sets))


def controls():
    checked = 0
    # All collections of nonempty subsets of a 3-element set, plus 512
    # random larger collections, using a distinct cardinality enumeration.
    r = Random(67607)
    menu = [[j for j in range(1,8) if mask>>(j-1)&1] for mask in range(128)]
    menu += [r.sample(range(1,64),10) for _ in range(512)]
    for sets in menu:
        optimum = max(k for k in range(len(sets)+1) if any(
            all(a&b==0 for a,b in combinations(group,2)) for group in combinations(sets,k)))
        assert len(packing(set(sets))) == optimum
        checked += 1
    return checked


def run():
    t0 = perf_counter()
    small = controls()
    r = Random(67670)
    wires = csv_rows()
    inv = slots()[0]
    deck = draw_source()[0]
    records = {}
    for origin in ORIGINS:
        for mode in ['raw','raw3','I','G','J','close']:
            start = 1 if mode=='raw' else 3
            styles = ['same'] if mode in ('raw','raw3','I') else ['same','face-first','turn-first']
            for style in styles:
                face,turn = pairs(wires,origin,start,style)
                bits = [[int(2*(z*4.656612875e-10)) for z in draw] for draw in face]
                rows,synthetic = [],[]
                for w,z,draws in zip(wires,bits,turn):
                    actual = w[start:]
                    if mode.startswith('raw'):
                        row = [inv[y] for y in actual]
                    else:
                        m = 'G' if mode=='I' else mode
                        shifts = [0 if mode=='I' else int(82*(s*4.656612875e-10)) for s in draws]
                        row = inverse(actual,m,shifts,deck[:])
                        assert forward(row,m,shifts,inv[:])==actual
                    assert len(z)==len(row)
                    rows.append(row)
                    active = [r.randrange(3) for _ in range(27)]
                    sample = []
                    for bit in z:
                        x = r.randrange(27)
                        sample.append(27*active[x]+x)
                        active[x] = (active[x]+bit+1)%3
                    synthetic.append(sample)
                good = analyze(synthetic,bits)
                verify(good,synthetic,face)
                assert not good['empty'] and not good['bit'] and len(good['disjoint'])<=2
                report = analyze(rows,bits)
                verify(report,rows,face)
                records['/'.join([mode,origin,style])] = report
    assert len(records)==72
    for mode in ['raw','raw3','I','G','J','close']:
        part = [r for tag,r in records.items() if tag.split('/')[0]==mode]
        lens = [len(v['disjoint']) for v in part]
        print(mode,len(part),sum(v['empty'] is not None for v in part),min(lens),max(lens),
              sum(v['bit'] is not None for v in part))
    print(records['raw/common/same'])
    out = dict(tiny=small,controls=len(records),menu=records,seconds=perf_counter()-t0)
    (OUT/'remember.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['seconds'])


if __name__ == '__main__':
    run()
