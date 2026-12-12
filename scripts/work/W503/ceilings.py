"""Sharp bounds for within-track rearrangement. All offsets are zero-based."""
from itertools import permutations, product
import json
from pathlib import Path
import time
import unicodedata

import maze as m
from capacity import ORDER,columns

ALL = list(permutations(range(4)))


def runes(lang):
    en = lang=='EN'
    filename = 'english_pg5186' if en else 'finnish_pg7000'
    rows = Path(f'data/reference_texts/kalevala_{filename}.txt').read_text().splitlines()
    start,stop = (1238,25295) if en else (95,23209)
    titles = [i for i in range(start-1,stop-1)
              if (rows[i].startswith('RUNE ') if en else rows[i].strip().endswith(' runo'))]
    assert len(titles)==50
    result = []
    for i,j in zip(titles,titles[1:]+[stop-1]):
        lines = [s for s in rows[i+1+int(en):j] if s!='BOOK II']
        raw = unicodedata.normalize('NFC',' '.join(lines)).upper()
        words = ''.join(c for c in raw if c in m.ABC[:30]).split()
        result.append(bytes(m.ABC.index(c) for c in ' '.join(words)))
    return result


def bit_index(texts):
    # A sentinel between runes has no occurrence mask.
    text = bytes([255]).join(texts)
    bins = [bytearray((len(text)+7)//8) for _ in range(30)]
    for i,x in enumerate(text):
        if x!=255:
            bins[x][i//8] |= 1<<(i%8)
    return text,[int.from_bytes(b,'little') for b in bins]


def stock(groups):
    return tuple(tuple(g.count(x) for x in range(30)) for g in groups)


def longest(index,s,orders,minimum=0):
    text,bits = index
    best = minimum
    limits = {}
    for order in orders:
        f = stock(columns(s,order))
        for r in range(4):
            t = f[r:]+f[:r]
            limits[t] = max(limits.get(t,0),len(s)-r)
    cache = {}
    for t,limit in limits.items():
        if limit<=best:
            continue
        masks = []
        for v in t:
            if v not in cache:
                cache[v] = sum(b for b,c in zip(bits,v) if c)
            masks.append(cache[v])
        # Filter by membership, then check multiplicities on remaining starts.
        possible = masks[0]
        for j in range(1,best+1):
            possible &= masks[j%4]>>j
            if not possible:
                break
        if not possible:
            continue
        # A run exceeding the old record has to survive this filter.
        while possible:
            i = possible.bit_length()-1
            possible ^= 1<<i
            remain = [list(v) for v in t]
            for j,x in enumerate(text[i:i+limit]):
                if x==255 or remain[j%4][x]==0:
                    break
                remain[j%4][x] -= 1
                best = max(best,j+1)
            if best==limit:
                break
    return best


def tiny():
    for n in range(1,10):
        s = [i%3 for i in range(n)]
        texts = [bytes([2,0,2,1,1,1,0,0,2,1]),bytes([0,2,0,1,0,2,0,2,1])]
        for orders in ([ORDER],ALL):
            best = 0
            for order in orders:
                tracks = columns(s,order)
                for tup in product(*(permutations(t) for t in tracks)):
                    p = bytes(tup[i%4][i//4] for i in range(n))
                    for i in range(n):
                        while i+best<n and any(p[i:i+best+1] in t for t in texts):
                            best += 1
            assert best==longest(bit_index(texts),s,orders)
    for p in m.verse():
        ranks = [m.ABC.index(x) for x in p]
        source = bit_index([bytes(ranks)])
        for a in m.MENU:
            c = m.encode(ranks,a)
            s = [(x-(1 if a[-1]=='+' else -1)*m.KEY[i%4])%83 for i,x in enumerate(c)]
            assert longest(source,s,[ORDER])==len(p)
            s[0] = 82
            assert longest(source,s,ALL)<len(p)


def main():
    start = time.perf_counter()
    tiny()
    data = [s[2:] for s in m.inputs()]
    out = {}
    for lang in ['EN','FI']:
        texts = runes(lang)
        idx = bit_index(texts)
        out[lang] = dict(chars=sum(map(len,texts)))
        for sign in [1,-1]:
            fixed,free = [],[]
            for c in data:
                s = [(x-sign*m.KEY[i%4])%83 for i,x in enumerate(c)]
                # Begin at four only when a length-four witness is separately checked.
                f = longest(idx,s,[ORDER],3)
                assert f>3
                fixed.append(f)
                free.append(longest(idx,s,ALL,f))
            out[lang][str(sign)] = dict(fixed=fixed,free=free)
            print(lang,sign,fixed,free,flush=True)
    out['seconds'] = time.perf_counter()-start
    print(out['seconds'])
    (m.OUT/'ceilings.json').write_text(json.dumps(out,indent=1)+'\n')


if __name__=='__main__':
    main()
