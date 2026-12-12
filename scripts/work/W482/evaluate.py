from collections import Counter
from tree import TMP, OUT, load, save, digest, perf_counter, flatten, canonical, decode, w


def revealed():
    seal = load(OUT/'seal.json')
    assert digest(TMP/'lists.json') == seal['lists']
    assert digest(TMP/'packets.json') == seal['packets']
    assert digest(TMP/'evaluator.json') == load(OUT/'inputs.json')['evaluator.json']
    return zip(load(TMP/'packets.json'), load(TMP/'lists.json'), load(TMP/'evaluator.json'))


def run():
    t = perf_counter()
    results, counts = [], Counter()
    for packet, lists, key in revealed():
        idx = key['index']
        rows = decode(packet['menu'][idx], packet['reset'], packet['wires'])
        assert rows == [[h]+[key['bank'][w.LETTERS.index(c)] for c in word[:25]]
                        for h,word in zip(key['heads'],key['words'])]
        assert canonical(flatten(word[:25] for word in key['words'])) == bytes(packet['classes'])
        assert not any(i == idx for i, mutations in lists['wrong'])
        row = dict(rune=packet['rune'], classes=len(set(packet['classes'])),
                   truth=idx, offsets=key['offsets'], attempts=key['attempts'],
                   survivors=lists['legal'], wrong_hits=lists['wrong'])
        for name, indices in lists.items():
            if name in ('variants','wrong'):
                continue
            assert idx in indices
            row[name] = len(indices)
            counts[name] += len(indices)
        counts.update(dict(retained=1, unique=row['legal']==1,
                           improves=row['legal']<row['pair'],
                           converts=row['legal']==1<row['pair'],
                           improves_legal=row['legal']<row['pair_legal'],
                           swaps=lists['variants'][0], variants=lists['variants'][1],
                           wrong_bases=len(lists['wrong'])))
        row['changes'] = lists['variants']
        results.append(row)
        print(row['rune'],*(row[k] for k in ('classes','pair','repeats','chart','legal','pair_size','pair_sites')))
    tiny = load(OUT/'tiny.json')
    assert tiny['bases']==120
    passed = counts['retained']==24 and counts['unique']>=18 and counts['improves']>=12
    print(counts, passed)
    save(OUT/'main.json', dict(utc=w.utc(), results=results, totals=counts, passed=passed, seconds=perf_counter()-t))


if __name__ == '__main__':
    run()
