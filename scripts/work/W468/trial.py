"""W468 literal routes. Run from repository root with python3 -B."""
import csv
import json
import random
import sys
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product, groupby
from pathlib import Path
from time import perf_counter

sys.path.append(str(Path(__file__).resolve().parents[1] / 'W060'))
from gate import euler_draw
from solver import ALPHABET
from replay import CHART

OUT = Path('results/work/W468')
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
KEYS = dict(K='KNOWLEDGETHROUGHPAIN', W='WISDOMTHROUGHSACRIFICE')
MENU = list(product(KEYS, ['body','pair'], ['012','210'], ['ST','-T','S-','--']))
TEXTS = ['THE LAST BOAT HAD LEFT THE HARBOUR WHEN WE ARRIVED. WE WALKED HOME ALONG THE SHORE. ',
         'KUN SAAVUIMME SATAMAAN VIIMEINEN VENE OLI JO LÄHTENYT. KÄVELIMME KOTIIN RANTAA PITKIN. ',
         ALPHABET]


def panels():
    records = json.loads(Path('data/derived/messages.json').read_text())['messages']
    with open('data/derived/trigrams.csv') as f:
        groups = {name:list(rows) for name,rows in groupby(csv.DictReader(f),lambda r:r['message'])}
    assert set(records) == set(groups) == set(NAMES)
    packet, sizes = [], []
    for name in NAMES:
        rows = records[name]['rows']
        reconstructed, spans = [], []
        for k in range(0,len(rows),2):
            u,v = rows[k:k+2]
            pair = []
            for j in range(0,len(u),3):
                if j+1 < len(u):
                    pair.append((u[j],u[j+1],v[j]))
                if j+2 < len(v):
                    pair.append((v[j+2],v[j+1],u[j+2]))
            assert 3*len(pair) == len(u)+len(v)
            spans.append(len(pair))
            for a,b,c in pair:
                r = groups[name][len(reconstructed)]
                assert int(r['index']) == len(reconstructed) and int(r['row_pair']) == k//2
                assert r['digits_base5'] == f'{a}{b}{c}' and int(r['value']) == 25*a+5*b+c
                reconstructed.append(int(r['value']))
        assert reconstructed == records[name]['values'] and reconstructed[1] == 66
        spans[0] -= 2
        sizes.append(spans)
        packet.append(reconstructed)
    assert set(x for row in packet for x in row[1:]) == set(range(83))
    return packet,sizes


def pairs(x):
    return list(zip(x,x[1:]))


def packets(original):
    yield 'eyes',0,0,original,0
    master = random.Random(20261203468)
    for family in ['hist','euler']:
        seen = set()
        for i in range(1,40):
            seed = master.getrandbits(64)
            rng = random.Random(seed)
            draw,attempts = [],0
            for row in original:
                if family == 'hist':
                    for attempt in range(1,10001):
                        tail = row[25:]
                        rng.shuffle(tail)
                        new = row[:25]+tail
                        if all(a != b for a,b in pairs(new[1:])):
                            break
                    else:
                        raise RuntimeError('shuffle limit')
                    attempts = max(attempt,attempts)
                else:
                    new = row[:24]+euler_draw(row[24:],rng)
                    assert new[-1]==row[-1] and Counter(pairs(new))==Counter(pairs(row))
                assert new[:25]==row[:25] and Counter(new)==Counter(row)
                assert all(a != b for a,b in pairs(new[1:]))
                draw.append(new)
            fingerprint = tuple(map(tuple,draw))
            assert fingerprint not in seen
            seen.add(fingerprint)
            yield family,i,seed,draw,attempts


def blocks(sizes,s):
    width = len(KEYS[s[0]])
    pos = 2
    for span in (sizes if s[1]=='pair' else [sum(sizes)]):
        for j in range(0,span,width):
            n = min(width,span-j)
            yield slice(pos,pos+n)
            pos += n


DIGITS = [(i//25,i//5%5,i%5) for i in range(125)]


def route(x,s,decode):
    key,_,order,arm = s
    word = KEYS[key]
    n = len(x)
    columns = list(range(n))
    if 'S' in arm:
        columns.sort(key=word.__getitem__)
    shifts = [ord(c)-65 if 'T' in arm else 0 for c in word[:n]]
    if decode:
        flat = [d for v,t in zip(x,shifts) for d in DIGITS[(v-t)%125]]
        y = [0]*n
        for r,lane in enumerate(map(int,order)):
            for j,col in enumerate(columns):
                y[col] += flat[r*n+j]*(25,5,1)[lane]
        return y
    flat = [DIGITS[x[j]][lane] for lane in map(int,order) for j in columns]
    return [(25*flat[3*i]+5*flat[3*i+1]+flat[3*i+2]+t)%125 for i,t in enumerate(shifts)]


@lru_cache(None)
def permutation(n,s):
    """Independent source digit -> output digit. Count predecessors including ties."""
    w = KEYS[s[0]][:n]
    mapping = []
    for j,c in enumerate(w):
        slot = (sum(b<c for b in w)+w[:j].count(c)) if s[3][0]=='S' else j
        for lane in range(3):
            rank = lane if s[2]=='012' else 2-lane
            mapping.append(rank*n+slot)
    assert sorted(mapping)==list(range(3*n))
    return mapping, [ord(c)-ord('A') if s[3][1]=='T' else 0 for c in w]


def independent(x,s,decode):
    idx,offset = permutation(len(x),s)
    result = [0]*len(x)
    for src,dst in enumerate(idx):
        if decode:
            src,dst = dst,src
        i,j = divmod(src,3)
        val = (x[i]-offset[i])%125 if decode else x[i]
        result[dst//3] += val//5**(2-j)%5 * 5**(2-dst%3)
    return result if decode else [(a+b)%125 for a,b in zip(result,offset)]


def preflight():
    assert ALPHABET==CHART and len(set(CHART))==83
    vectors = plants = 0
    for s in MENU:
        for n in range(1,len(KEYS[s[0]])+1):
            for v in range(125):
                x = [(v+37*j)%125 for j in range(n)]
                for inverse in (True,False):
                    y = route(x,s,inverse)
                    assert y==independent(x,s,inverse) and independent(y,s,not inverse)==x
                    vectors += 1
        for t in TEXTS:
            sizes = [24,26,26,26,17]
            row = [50,66]+[ALPHABET.index(c) for c in (t*3)[:sum(sizes)]]
            enc = row[:2]
            for b in blocks(sizes,s):
                enc.extend(route(row[b],s,False))
            dec = enc[:2]
            for b in blocks(sizes,s):
                assert route(enc[b],s,True)==independent(enc[b],s,True)
                dec.extend(independent(enc[b],s,True))
            assert dec==row and ''.join(CHART[x] for x in dec[2:])==(t*3)[:sum(sizes)]
            plants += 1
    return dict(vectors=vectors,plants=plants)


def review(offers):
    result = {}
    for family,rows in offers.items():
        rows.sort(key=lambda t:(-sum(c.isalpha() for c in t[2]),t[0],t[1]))
        result[family] = dict(count=len(rows),read=rows if family=='eyes' else rows[:2])
    return result


def main():
    start = perf_counter()
    report = preflight()
    print(report,flush=True)
    data,sizes = panels()
    draws = list(packets(data))
    report['sizes'] = sizes
    report['controls'] = [[f,i,str(seed),tries,sum(a!=b for r,t in zip(data,d) for a,b in zip(r,t)),
                           sha256(bytes(sum(d,[]))).hexdigest()] for f,i,seed,d,tries in draws]
    report['settings'] = {}
    for s in MENU:
        offers = {f:[] for f in ['eyes','hist','euler']}
        whole = {f:[] for f in offers}
        scores = []
        for f,i,_,draw,_ in draws:
            bad, texts, support, first = [],[],set(),[]
            for p,(row,spans) in enumerate(zip(draw,sizes)):
                plain = row[:2]
                for b in blocks(spans,s):
                    x = route(row[b],s,True)
                    assert x==independent(row[b],s,True) and independent(x,s,False)==row[b]
                    plain.extend(x)
                assert len(plain)==len(row) and plain[:2]==data[p][:2]
                support.update(plain[2:])
                illegal = [j for j,v in enumerate(plain[2:]) if v>=83]
                bad.append(len(illegal))
                first.append(illegal[0] if illegal else None)
                if not illegal:
                    text = ''.join(ALPHABET[v] for v in plain[2:])
                    offers[f].append((i,p,text))
                    texts.append(text)
            if len(texts)==9:
                whole[f].append((i,0,'\n'.join(texts)))
            scores.append([sum(bad),len(support),min(bad)])
            if f=='eyes':
                eye = dict(invalid=bad,first=first)
        report['settings'][' '.join(s)] = dict(**eye,scores=scores,bodies=review(offers),packets=review(whole))
    report['seconds'] = perf_counter()-start
    (OUT/'trial.json').write_text(json.dumps(report,ensure_ascii=False)+'\n')
    print(report['seconds'])


if __name__=='__main__':
    main()
