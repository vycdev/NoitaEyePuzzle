"""Literal inversion, independently encrypted prefixes and bilingual fork controls."""
import itertools as it
import random
import time
from collections import Counter
from model import (ALPHA, CAP, COPY, KEYWORDS, OUT, PANELS, ROOT, SEED, books, cells, encode,
                   literal, physical, save, sha, slots, tables, wires)
from independent import Reference, check_deal, digits


def invert(ys,tab,lookup,m):
    h = 1
    text = ''
    for y in ys:
        r = tab[h][y]
        if r not in lookup:
            return text, r
        ch,b = lookup[r]
        text += ch
        h = (h*2+b) if h < 1<<m else (1<<m) | ((h*2+b) % (1<<m))
    return text,None


def lookup(key):
    return {r:(ch,b) for ch,(r,b) in key.items()}


def test_forks(rng,cell,ref,lang,source,kw,a,mismatch,stats):
    key = literal(lang,kw,a)
    alpha = ALPHA[lang]
    # Two four-letter blocks, identical or opposite bits in every changed position.
    start = rng.randrange(0,len(source)-112+cell.start)
    left = source[start:start+112-cell.start]
    right = list(left)
    for k in (*range(25,29), *range(33,37)):
        t = k-cell.start
        c = left[t]
        right[t] = rng.choice([d for d in alpha if c!=d and key[d][1]^key[c][1]==mismatch])
    texts = left, ''.join(right)
    ws = [encode(cell,i,s,key) for i,s in enumerate(texts)]
    tab = tables(cell)
    for i,w in enumerate(ws):
        assert w[:cell.start]==cell.frame(i)
        assert slots(cell,w)==bytes(ref.y(w))
        assert invert(slots(cell,w),tab,lookup(key),cell.width)==(texts[i],None)
        assert ref.literal(w,alpha,kw,a)==(texts[i],None)
        stats['characters'] += len(texts[i])
    # Contradict the first rank with an unused legal card, preserving external frame.
    hole = next(r for r in range(82) if r not in lookup(key))
    bad = ws[0][:cell.start]+bytes([physical(cell,cell.previous(),())[hole]])
    assert invert(slots(cell,bad),tab,lookup(key),cell.width)==('',hole)
    assert ref.literal(bad,alpha,kw,a)==('',hole)
    stats['bad'] += 1
    H = [(),()]
    prev = [cell.previous()]*2
    merged = set()
    for k in range(cell.start,len(ws[0])):
        r,bit = zip(*(key[s[k-cell.start]] for s in texts))
        rows = [physical(cell,prev[i],H[i]) for i in range(2)]
        assert (rows[0]==rows[1]) == (prev[0]==prev[1] and H[0]==H[1])
        assert all(rows[i][r[i]]==ws[i][k] for i in range(2))
        if k in COPY:
            assert r[0]==r[1]
        # Inflate each stable index past its own hole. This predicts even accidental matches.
        y = [tab[int('1'+''.join(map(str,H[i])),2)].index(r[i]) for i in range(2)]
        holes = [ref.pos[g] for g in prev]
        same = ws[0][k]==ws[1][k]
        assert same == (y[0]+(y[0]>=holes[0])==y[1]+(y[1]>=holes[1]))
        if H[0]==H[1] and r[0]==r[1]:
            assert same == (not min(holes)<=y[0]<max(holes))
        if k>=37 or 29<=k<33:
            fork = 37 if k>=37 else 29
            if (k-fork)>=cell.width:
                assert H[0]==H[1]
            if same and H[0]!=H[1]:
                stats['accidental'] += 1
            if H[0]==H[1] and not same:
                stats['straddled'] += 1
            if fork in merged:
                assert same and rows[0]==rows[1]
            if same and bit[0]==bit[1] and H[0]==H[1]:
                merged.add(fork)
        H = [(*h,b)[-cell.width:] for h,b in zip(H,bit)]
        prev = [w[k] for w in ws]
    stats['pairs'] += 1
    for fork,end in ((29,33),(37,50)):
        stats[f'all_equal_{fork}'] += ws[0][fork:end]==ws[1][fork:end]
        stats[f'final_equal_{fork}'] += ws[0][end-1]==ws[1][end-1]
    stats['both_equal'] += all(ws[0][k]==ws[1][k] for k in COPY)
    stats['synchronized_by_end'] += 37 in merged


def controls():
    begin = time.perf_counter()
    check_deal()
    rng = random.Random(SEED)
    by, src = {}, {}
    for lang,book,digest in books():
        label = ('EN','FI')[lang]
        src[label]=dict(raw=digest,normalized=sha(book.encode()),n=len(book))
        for cell in cells():
            ref = Reference(cell)
            tab = tables(cell)
            assert tab==ref.tables() and len(set(tab))==len(tab)
            for i,kw in enumerate(KEYWORDS):
                for mismatch in (0,1):
                    stats = by.setdefault(f'{label}-{cell.width}-{mismatch}',Counter())
                    test_forks(rng,cell,ref,lang,book,kw,rng.randrange(82),mismatch,stats)
    save('forks.json',dict(books=src,by=by,seconds=time.perf_counter()-begin))
    print('forks',sum((v for v in by.values()),Counter()),time.perf_counter()-begin,flush=True)


def run():
    begin = time.perf_counter()
    ws = wires()
    assert ws==digits()
    records,read = {},[]
    for cell in cells():
        ref = Reference(cell)
        tab = tables(cell)
        ys = [slots(cell,w) for w in ws]
        assert ys==[bytes(ref.y(w)) for w in ws]
        assert all(w[:cell.start]==cell.frame(i) for i,w in enumerate(ws))
        # One byte per failure length and one per forced rank, 255 for success.
        stream = bytearray()
        programs, masks = set(),set()
        summary = []
        for lang,kw in it.product(ALPHA,KEYWORDS):
            counts,complete = Counter(),[0]*9
            for a in range(82):
                key = literal(lang,kw,a)
                code = tuple(key[ch] for ch in ALPHA[lang])
                assert code not in programs
                programs.add(code)
                masks.add(tuple(sorted(code)))
                rev = lookup(key)
                for i,y in enumerate(ys):
                    s,r = invert(y,tab,rev,cell.width)
                    assert (s,r)==ref.literal(ws[i],ALPHA[lang],kw,a)
                    assert encode(cell,i,s,key)==ws[i][:cell.start+len(s)]
                    if r is not None:
                        # Re-insert the failing symbol as a raw unused slot and verify the wire.
                        t = len(s)+cell.start
                        prev = ws[i][t-1] if s else cell.previous()
                        row = physical(cell,prev,[key[c][1] for c in s[-cell.width:]])
                        assert row[r]==ws[i][t]
                    else:
                        complete[i] += 1
                    if r is None or len(s)>=20:
                        read.append([cell.name,lang,kw,a,PANELS[i],s,r])
                    stream.extend((len(s),255 if r is None else r))
                    counts[len(s)] += 1
            summary.append([max(counts),sum(complete),sum(k*n for k,n in counts.items())])
        # Exact failure records are deterministic. Commit hashes plus counts per program family.
        records[cell.name] = dict(rows=summary,settings=len(programs),distinct_slot_bit_maps=len(masks),
                                  first_fault_sha=sha(stream),faults=sorted(Counter(stream[::2]).items()))
    inputs = {path:sha((ROOT/path).read_bytes()) for path in
              ['data/derived/messages.json','data/derived/trigrams.csv','results/work/W671/deck.json']}
    save('literal.json',dict(inputs=inputs,lens=list(map(len,ws)),kw=KEYWORDS,records=records,read=read,
                             seconds=time.perf_counter()-begin))
    print('complete',sum(r[1] for v in records.values() for r in v['rows']),
          'max',max(r[0] for v in records.values() for r in v['rows']), 'read',read,time.perf_counter()-begin)


if __name__=='__main__':
    controls()
    run()
