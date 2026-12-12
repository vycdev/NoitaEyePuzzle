"""Count outside-alphabet costs, never materializing a candidate decipherment."""
from collections import Counter
import itertools
import json
import time
from contrast import packet, sample
from deadline import MENU, OUT, HEAD, ALPHABET, LENGTHS, translate, inputs

LETTERS = ''.join(c for c in ALPHABET if c.isalpha() or c==' ')
BANKS = [HEAD, LETTERS, LETTERS + """.,:;?!'"-()"""]
MASK = (1<<32)-1


def envelope(rows,word,sign,bank):
    support = {(ALPHABET.index(p)+sign*ALPHABET.index(k))%83 for p in bank for k in word}
    bad = sorted(set(range(83))-support)
    assert bad==[x for x in range(83) if all(ALPHABET[(x-sign*(ord(k)-65))%83] not in bank for k in word)]
    counts,spans = [],[]
    for row in rows:
        stop = [-1]+[i for i,x in enumerate(row) if x in bad]+[len(row)]
        counts.append(len(stop)-2)
        spans.append(max(b-a-1 for a,b in zip(stop,stop[1:])))
    return dict(bad=bad,counts=counts,spans=spans)


def costs(rows,word,sign,bank):
    # Index by t and cumulative extra displacement mod phrase length.
    m = len(word)
    tables = [[0]*m for _ in range(max(map(len,rows)))]
    for row in rows:
        origin = 0
        for t,c in enumerate(row):
            for d in range(m):
                k = word[(origin+d)%m]
                tables[t][d] += ALPHABET[(c-sign*ALPHABET.index(k))%83] not in bank
            origin += c+1
    return tables


def phase_costs(tables,total):
    m = len(tables[0])
    return [[sum(tables[t][(d+t//8*total)%m] for t in range(r,len(tables),8))
             for d in range(m)] for r in range(8)]


def unpack(poly):
    hist = {}
    i = 0
    while poly:
        if poly&MASK:
            hist[i] = poly&MASK
        poly >>= 32
        i += 1
    return hist


def distribution(tables,limit=9):
    # Each coefficient has at most (limit+1)^8 paths, so 32-bit slots suffice.
    m = len(tables[0])
    all_counts = 0
    for total in range(8*limit+1):
        costs_by_phase = phase_costs(tables,total)
        states = {0:1}
        for r,fees in enumerate(costs_by_phase):
            nxt = Counter()
            for s,poly in states.items():
                charged = poly << (32*fees[s%m])
                for v in range(max(s,total-(7-r)*limit),min(s+limit,total)+1):
                    nxt[v] += charged
            states = nxt
        all_counts += states[total]
    hist = unpack(all_counts)
    assert sum(hist.values())==(limit+1)**8
    return hist


def halves(rows,word,sign,bank):
    # Independent route. Charge four positions from each end, using suffix
    # digit sums on the right. Only the total modulo m influences whole cycles.
    m = len(word)
    invalid = [[int(ALPHABET[(c-sign*(ord(k)-65))%83] not in bank) for k in word] for c in range(83)]
    raw = [(i//8,i%8,(sum(row[:i])+i)%m,invalid[c]) for row in rows for i,c in enumerate(row)]
    patterns = [(a,a+b,a+b+c,a+b+c+d) for a,b,c,d in itertools.product(range(10),repeat=4)]
    result = Counter()
    for delta in range(m):
        fees = [[0]*m for _ in range(8)]
        for q,r,origin,flags in raw:
            j = (origin+q*delta)%m
            for z in range(m):
                fees[r][z] += flags[(j+z)%m]
        a,b,c,d,e,f,g,h = fees
        left = [Counter() for _ in range(m)]
        right = [Counter() for _ in range(m)]
        for x,y,z,s in patterns:
            left[s%m][a[0]+b[x]+c[y%m]+d[z%m]] += 1
            right[s%m][h[(delta-x)%m]+g[(delta-y)%m]+f[(delta-z)%m]+e[(delta-s)%m]] += 1
        for u,first in enumerate(left):
            for i,n in first.items():
                for j,k in right[(delta-u)%m].items():
                    result[i+j] += n*k
    return dict(result)


def tiny(arm,bank):
    from contrast import decode
    word,sign,_ = arm
    short = [[(j+t*19)%83 for t in range(21)] for j in (2,47)]
    exact = Counter()
    for digits in itertools.product('012',repeat=8):
        setting = (word,sign,''.join(digits))
        exact[sum(ALPHABET[v] not in bank for row in short for v in decode(row,setting)[0])] += 1
    assert distribution(costs(short,word,sign,bank),2)==exact


def plants():
    records = json.loads((OUT/'contrast.json').read_text())['positive']
    texts = {l:sample(l) for l in ('EN','FI')}
    for lang,a,i,starts,runs,heads in records:
        word,sign,date = MENU[a]
        rows = []
        for pos,n in zip(starts,LENGTHS):
            p = [ALPHABET.index(x) for x in texts[lang][pos:pos+n-1]]
            rows.append(translate(p,MENU[a],False)[0])
        assert sum(envelope(rows,word,sign,HEAD)['counts'])==0
        # The generating digit path contributes to the constant coefficient.
        digits = list(map(int,date))
        fees = phase_costs(costs(rows,word,sign,HEAD),sum(digits))
        assert not sum(fees[r][sum(digits[:r])%len(word)] for r in range(8))
        assert all(set(HEAD)<=set(b) for b in BANKS)
    return len(records)


def main():
    start = time.perf_counter()
    rows = packet()
    assert rows==inputs()[1]
    result = dict(banks=BANKS,plants=plants(),entries=[])
    for a in range(0,12,3):
        word,sign,_ = MENU[a]
        for j,bank in enumerate(BANKS):
            env = envelope(rows,word,sign,bank)
            tiny(MENU[a],bank)
            hist = distribution(costs(rows,word,sign,bank))
            assert hist==halves(rows,word,sign,bank)
            assert min(hist)>=sum(env['counts'])
            few = sum(n for k,n in hist.items() if k*10<=sum(map(len,rows)))
            print(a,j,env['bad'],sum(env['counts']),max(env['spans']),min(hist),max(hist),few,flush=True)
            result['entries'].append(dict(arm=a,bank=j,envelope=env,histogram=hist,atMostTenPercent=few))
    result['seconds'] = time.perf_counter()-start
    print(result['seconds'])
    (OUT/'support.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
