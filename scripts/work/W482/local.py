from collections import Counter
from itertools import combinations
from tree import (OUT, TMP, score, w, flatten, canonical, save, digest, perf_counter,
                  pair_check, inverse, legal)
from evaluate import revealed


def neighbors(base):
    for i, j in combinations(range(len(base)),2):
        b = base.copy()
        b[i], b[j] = b[j], b[i]
        yield b


def classify(packet, key, menu, lists):
    reset, wires = packet['reset'], packet['wires']
    original = [[h]+[key['bank'][w.LETTERS.index(c)] for c in word[:25]]
                for h,word in zip(key['heads'],key['words'])]
    classes = bytes(packet['classes'])
    local = [canonical(classes[i:i+25]) for i in range(0,225,25)]
    strata = {name:Counter() for name in ('legal','known')}
    examples = {}
    keep = {k:set(lists[k]) for k in ('legal','pair_legal','repeats','pair_injective')}
    for idx in lists['pair_legal']:
        base = menu[idx]
        rows = []
        for wire in wires:
            deck = reset
            r = []
            for glyph in wire:
                deck = [deck[j] for j in base]
                x = deck.index(glyph)
                deck[0],deck[x] = deck[x],deck[0]
                r.append(x)
            rows.append(r)
        assert pair_check(rows, packet['depths']) and all(legal(base, rows, 27))
        known = base.index(0) not in key['bank'] and set(flatten(rows)) <= set(key['bank'])
        body = flatten(r[1:] for r in rows)
        within = [canonical(r[1:]) for r in rows] == local
        repeats = len(set(zip(body, classes))) == len(set(classes))
        distinct = len(set(zip(body, classes))) == len(set(body))
        chart = canonical(body) == classes
        assert (chart,repeats,distinct) == tuple(idx in keep[x] for x in ('legal','repeats','pair_injective'))
        for label in ('legal','known') if known else ('legal',):
            strata[label].update(dict(pair=1, within=within, within_repeats=within and repeats,
                                repeats=repeats, distinct=distinct, chart=chart, identical=rows==original,
                                body_same=rows==original or all(x[1:]==y[1:] for x,y in zip(rows,original))))
        for tag, flag in [('cross_repeat',within and not repeats),('collision',repeats and not distinct),
                          ('changed',chart and rows!=original),('alias',rows==original)]:
            if flag and tag not in examples:
                examples[tag] = idx
    return strata, examples


def run():
    t = perf_counter()
    records, decisions = [], []
    for packet, main, key in revealed():
        menu = list(neighbors(packet['menu'][key['index']]))
        lists = score(packet,menu)
        strata, examples = classify(packet,key,menu,lists)
        decisions.append(lists)
        row = dict(rune=packet['rune'], prior=sum(b.index(0) not in key['bank'] for b in menu),
                   stages={k:len(v) for k,v in lists.items() if k!='variants'},
                   examples=examples, wrong_hits=lists['wrong'], **strata)
        records.append(row)
        print(row['rune'],row['legal'],row['known']['chart'],len(row['wrong_hits']),flush=True)
    save(TMP/'local.json',decisions)
    save(OUT/'local.json',dict(records=records, seconds=perf_counter()-t,
                                lists=digest(TMP/'local.json')))


if __name__ == '__main__':
    run()
