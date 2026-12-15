"""Generate the three primary inputs and compare all population decisions."""
from common import *


def packets():
    pair, pins = i14.panels()
    rows = w21.load_messages()
    assert rows == w21.load_trigrams() == i54.prior.w9.load_wires()
    assert [bytes(rows[i]) for i in [0, 6]] == list(pair)
    decks = i14.decks()
    assert {k: list(v) for k, v in decks.items() if k != 'D1'} == i54.prior.deals()
    assert decks['D'] == decks['D1']
    yield 'eye', rows, decks, pins
    for i in range(8):
        rel = rng('relabel/'+str(i)).sample(range(83), 83)
        yield 'R'+str(i), [[m[0]]+[rel[g] for g in m[1:]] for m in rows], decks, {}
    for i in range(8):
        idx = rng('head/'+str(i)).sample(range(74), 74)+list(range(74, 83))
        yield 'H'+str(i), rows, {k: bytes(v[j] for j in idx) for k, v in decks.items()}, {}


def get_inputs():
    traces, aliases, barred, known = {}, {}, [], {}
    for packet, rows, decks, pins in packets():
        known.update(pins)
        for (deck, stop), frame, o in settings:
            B = decks[deck]
            tag = f'{packet}.{deck}.{frame}.{"IW"[1-o]}'
            ys = tuple(sd_check(B, rows[p], frame) for p in (0, 6))
            if None in ys:
                assert ys == (None, None)
                barred.append(tag)
                continue
            traces[tag] = (stop, o, ys)
            # Exact equality-surface aliases, including arbitrary common
            # column relabelling over the two observations.
            x = tables(stop)[1-o]
            q = np.tril_indices(64)
            order = {}
            sig = bytes(order.setdefault(int(v), len(order))
                        for y in ys for v in x[81*q[0]+q[1], np.frombuffer(y, 'u1')[q[0]]])
            aliases.setdefault(sig, []).append(tag)
    return traces, dict(pins=known, barred=barred, aliases=[v for v in aliases.values() if len(v)>1])


def main():
    assert (out/'controls.json').exists()
    inputs, meta = get_inputs()
    books_in = list(books())
    meta['books'] = {lang: dict(info, last1000=off[999]) for lang, a, text, off, info in books_in}
    for scope in ['comparisons', 'subset', 'full']:
        cells = {t: v for t, v in inputs.items() if t.startswith('eye.') == (scope != 'comparisons')}
        with (tmp/(scope+'.in')).open('w') as f:
            for lang, a, text, off, _ in books_in:
                if scope != 'full':
                    off = off[:1000]
                    text = text[:off[-1]+64]
                f.write(line([64, len(cells), 1]))
                put_book(f, text, off)
                for tag, config in cells.items():
                    put_cell(f, lang+'.'+tag, *config)
        result, record = compare(scope, 600 if scope == 'comparisons' else 900)
        for tag, row in result.items():
            n = meta['books'][tag[:2]]['starts'] if scope == 'full' else 1000
            for key, cell in row.items():
                for p, side in enumerate(cell['sides']):
                    assert sum(side['first'].values()) == n
                    for h, length in enumerate(tiers[p]):
                        assert sum(m for j, m in side['first'].items() if j >= length) == side['hits'][h][0]
        meta[scope] = record
        save(scope, result)
    save('inputs', meta)


if __name__ == '__main__':
    main()
