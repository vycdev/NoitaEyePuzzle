"""Audit native survivor output by physical decks, then compare chart disclosures."""
from collections import Counter
from itertools import combinations
from bank import raw
from tree import (TMP, OUT, w, load, save, digest, flatten, canonical, swaps,
                  perf_counter, pair_check, inverse)
from evaluate import revealed
from graph import trajectory
from calibrate import read_physical


def invert(base,wires,stop):
    # Literal shuffled decks in reset naming. Re-execute each swap,
    # verifying emitted glyphs, independently of native jump tables.
    ib = inverse(base)
    used = set()
    rows = []
    step = 0
    for wire in wires:
        deck = list(range(83))
        row = []
        for glyph in wire:
            deck = [deck[j] for j in base]
            x = deck.index(glyph)
            deck[0],deck[x] = deck[x],deck[0]
            assert deck[0]==glyph
            step += 1
            used.add(x)
            row.append(x)
            if len(used)>27 or x in (0,ib[0]):
                assert step==stop
                return None
        rows.append(row)
    assert not stop
    return rows


def check(i,p,key,source,prior):
    b,orig,wires = raw(p,key)
    ref = bytes(p['classes'])
    variants = swaps(ref,p['depths'])
    full = canonical(flatten(r[1:] for r in orig))
    within = [canonical(r[1:26]) for r in orig]
    tally = [Counter() for _ in range(4)]
    counts = [1,3403,183762,5512860]
    tested = 0
    summaries = 0
    hits = []
    moves = list(combinations(range(83),2))
    one = set()
    while summaries<4:
        number,k,*rest = map(int,next(source).split())
        assert number==i
        if k<0:
            kind,n,s = rest
            assert kind==summaries and n==counts[kind] and tally[kind]['bank']==s
            summaries += 1
            continue
        a,j,c,d,fail = rest
        alt = b.copy()
        for x,y in [(a,j),(c,d)]:
            if x>=0:
                alt[x],alt[y]=alt[y],alt[x]
        assert sum(x!=y for x,y in zip(b,alt))==[0,2,3,4][k]
        rows = invert(alt,wires,fail)
        if fail:
            tested += 1
            continue
        t = tally[k]
        t['bank'] += 1
        if not pair_check(rows,p['depths']):
            continue
        t['pair'] += 1
        if k==1:
            one.add(moves.index((a,j)))
        signature = canonical(flatten(r[1:26] for r in rows))
        local = [canonical(r[1:26]) for r in rows]==within
        t['within'] += local
        if signature in variants:
            hits.append(dict(move=rest[:4],edits=variants[signature]))
            t['wrong'] += 1
        if signature!=ref:
            continue
        assert local
        t['global'] += 1
        t['new_path'] += trajectory(alt,26)!=trajectory(b,26)
        t['same_readers'] += rows==orig
        t['full'] += canonical(flatten(r[1:] for r in rows))==full
    assert tally[0]['same_readers']==1
    assert one.issubset(set(prior['pair_legal']))
    assert one.intersection(prior['legal'])=={idx for idx,e,x,y in
           load(OUT/'continuation.json')['records'][i]['local'] if not e and not x}
    return dict(rune=p['rune'],counts=tally,wrong=hits,rejections=tested)


if __name__ == '__main__':
    start = perf_counter()
    path = TMP/'candidates.txt'
    assert load(OUT/'native.json')['outputs']==digest(path)
    records = []
    with path.open() as f:
        for i,((p,_,key),prior) in enumerate(zip(revealed(),load(TMP/'local.json'))):
            row = check(i,p,key,f,prior)
            print(p['rune'],row['counts'][2]+row['counts'][3],flush=True)
            records.append(row)
        assert not f.read()
    save(OUT/'bank.json',dict(records=records,seconds=perf_counter()-start))
