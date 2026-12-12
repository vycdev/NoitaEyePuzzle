"""Count forced out-of-palette cells without selecting or returning any shifts."""
from itertools import product
import json
import time
from screen import A, INVERSE, OUT, books, data, forward

PALETTES = [A[:30],A[:30]+A[-15:],A[:30]+A[-15:]+".,!?:;'\"-()"]
FULL = (1<<83)-1


def table(palette):
    return [sum(1<<((z-A.index(c))%83) for c in palette) for z in range(83)]


def fewest(values, lookup):
    # Bit j in a binary counter tracks how many values a translate j covers.
    planes = []
    for z in values:
        carry = lookup[z]
        i = 0
        while carry and i<len(planes):
            carry,planes[i] = carry & planes[i], carry ^ planes[i]
            i += 1
        if carry:
            planes.append(carry)
    candidates = FULL
    maximum = 0
    for plane in reversed(planes):
        maximum *= 2
        if candidates & plane:
            maximum += 1
            candidates &= plane
    return len(values)-maximum


def columns(row, keyed, f, d):
    z = [(INVERSE[c]-f*v-(t//6)*d)%83 for t,(c,v) in enumerate(zip(row,
         [0]+([INVERSE[x] for x in row[:-1]] if keyed else row[:-1])))]
    return [z[r::6] for r in range(6)]


def check():
    assert [len(set(p)) for p in PALETTES]==[30,45,56]
    for palette in PALETTES:
        lookup = table(palette)
        for sample in product([0,5,21,35,67,82],repeat=4):
            assert fewest(sample,lookup)==min(sum(A[(x-j)%83] not in palette
                                                 for x in sample) for j in range(83))
        for arm in range(4):
            for text in [*books(),palette*3]:
                cols = columns(forward(text,arm),False,arm%2,(64,80)[arm//2])
                assert sum(fewest(col,lookup) for col in cols)==0
        for keyed in (0,1):
            for f in (0,1,29,82):
                for d in (0,1,64,80,82):
                    row = []
                    for t,ch in enumerate(palette*3):
                        prev = 0 if not row else INVERSE[row[-1]] if keyed else row[-1]
                        row.append(INVERSE.index((A.index(ch)+f*prev+d*(t//6)+7*(t%6))%83))
                    assert all(fewest(col,lookup)==0 for col in columns(row,keyed,f,d))


def measure(cols, lookup):
    local = [sum(fewest(col,lookup) for col in block) for block in cols]
    pool = sum(fewest(sum(group,[]),lookup) for group in zip(*cols))
    return [pool,sum(local),sum(sorted(local)[:3]),min(local)]+local


def main():
    start = time.perf_counter()
    check()
    packet = data()[2]
    tables = [table(p) for p in PALETTES]
    stats = {}
    for keyed in (0,1):
        for f in range(83):
            for d in range(83):
                cols = [columns(row,keyed,f,d) for row in packet]
                values = [measure(cols,lookup) for lookup in tables]
                for label in ['either','keyed' if keyed else 'wire']+(
                        [f'wire{f}'] if not keyed and f<=1 else []):
                    if label not in stats:
                        stats[label] = values
                    stats[label] = [[min(a,b) for a,b in zip(x,y)]
                                    for x,y in zip(stats[label],values)]
                if d in (64,80) and f<=1:
                    stats[f'{keyed}/{f}/{d}'] = values
        print(keyed,time.perf_counter()-start,flush=True)
    (OUT/'bounds.json').write_text(json.dumps(stats,indent=1)+'\n')
    for key,vals in stats.items():
        print(key,[x[:4] for x in vals])
    print('independent',[(sum(x[4:]),sum(sorted(x[4:])[:3])) for x in stats['either']])


if __name__=='__main__':
    main()
