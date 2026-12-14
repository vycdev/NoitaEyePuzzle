"""W717 controls before any Eye trace: generator, two decoders, planted EN/FI, enumeration, rejoin prediction."""
import json
import random
import sys
import time
from itertools import product
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w717lib as w

OUT = w.HERE / 'out'
OUT.mkdir(exist_ok=True)
CELLS = list(product(('label', 'deck'), (9, 82), ('gather', 'scatter'), (1, 3)))


def check_generator():
    rec = json.loads((w.SRC / 'results/work/W671/deck.json').read_text())
    assert (rec['initial_state'], rec['p'], rec['multiplier']) == (w.S, w.P, w.G)
    assert [w.state(t) for t in range(1, 83)] == rec['raw_draws']
    out = {}
    for stop in (9, 82):
        base, rows, end = w.materials(stop)
        pos, dest = w.materials2(stop)
        assert list(base[74:]) == rec['c0_by_id'] and w.inverse(pos) == base
        assert all(w.inverse(d) == q and q[0] == 0 and sorted(q) == list(range(83)) for q, d in zip(rows, dest))
        assert end == w.state(stop + 83 * 81)
        if stop == 82:
            assert list(base) == rec['deck'] and rec['state_after_shuffle'] == 278659395
        out[stop] = dict(state=w.state(stop), rows_end_state=end)
    assert out[9]['state'] == 1465118639 and out[82]['state'] == 278659395
    m1, m2 = w.messages(), w.messages_from_digits()
    assert m1 == m2 and bytes(x[0] for x in m1) == w.materials(82)[0][74:]
    assert all(x[1:3] == bytes([66, 5]) for x in m1)
    return out


def enumeration_check():
    """Ordered partitions vs brute-force words over an L-letter alphabet, L <= 5."""
    res = {}
    for L in range(2, 6):
        a = {w.from_blocks(b) for b in w.ordered_partitions(L)}
        letters = 'ABCDE'[:L]
        b = set()
        for word in product(letters, repeat=L):
            b.add(w.columnar(''.join(word)))
        # words over an L-letter alphabet realise every tie pattern of length L
        assert a == b, L
        res[L] = len(a)
    # literal columnar equals block assembly for real keywords
    for k in ('NOITA', 'KOLMISILMÄ', 'SAMPO', 'AB', 'MAGICK', 'EI VÄLTTÄMÄTTÄ'):
        order = sorted(set(k))
        blocks = tuple(order.index(c) for c in k)
        assert w.columnar(k) == w.from_blocks(blocks)
    return res


def plant_texts(rng, src, length):
    i = rng.randrange(len(src) - length)
    return src[i:i + length]


def round_trips(rng, texts, dirs):
    n = 0
    for cell, (name, perm) in product(CELLS, dirs):
        assign, stop, orient, start = cell
        base = w.materials(stop)[0]
        dm = w.card_to_row(perm, assign, base)
        for code in ('EN', 'FI'):
            for book in ('last', 'first'):
                bk = w.BOOKS[code + book]
                txt = plant_texts(rng, texts[code], 120)
                ranks = bytes(bk.index(c) + 1 for c in txt)
                frame = bytes([base[74], 66, 5][:start])
                g1, d1, t1 = w.physical(stop, orient, start, dm, ranks, encrypt=True)
                g2, p2, t2 = w.positions(stop, orient, start, dm, ranks, encrypt=True)
                assert t1 is None and t2 is None and g1 == g2 and w.inverse(p2) == d1
                assert all(a != b for a, b in zip(g1, g1[1:]))
                wire = frame + g1
                r1, e1, u1 = w.physical(stop, orient, start, dm, wire)
                r2, e2, u2 = w.positions(stop, orient, start, dm, wire)
                assert r1 == r2 == ranks and u1 is None and u2 is None and e1 == d1 and e2 == p2
                assert ''.join(bk[r - 1] for r in r1) == txt
                n += 1
    return n


def top_and_width(rng, dirs):
    n = 0
    for cell, (name, perm) in product(CELLS, dirs[:4]):
        assign, stop, orient, start = cell
        base = w.materials(stop)[0]
        dm = w.card_to_row(perm, assign, base)
        frame = bytes([base[74], 66, 5][:start])
        ranks = bytes(rng.randrange(1, 83) for _ in range(30))
        g, deck, _ = w.physical(stop, orient, start, dm, ranks, encrypt=True)
        bad = frame + g + bytes([deck[0]])
        assert w.physical(stop, orient, start, dm, bad)[2] == start + 30
        assert w.positions(stop, orient, start, dm, bad)[2] == start + 30
        n += 1
    return n


def rejoin_prediction(rng, texts, dirs):
    """Planted E1/W1-like pair: shared 24, fork 4, same 4, fork 4, same 13, then different.
    Under this family the deck depends on the wire only, so after a fork the same text
    should NOT give the same glyphs; tau fixed-point test must agree with direct rank equality."""
    stats = {'pairs': 0, 'identical_rejoin_glyphs': 0, 'max_equal_glyphs_in_17': 0}
    for cell, (name, perm) in product(CELLS, dirs):
        assign, stop, orient, start = cell
        base = w.materials(stop)[0]
        dm = w.card_to_row(perm, assign, base)
        bk = w.BOOKS['ENlast']
        a = plant_texts(rng, texts['EN'], 80)
        b = list(a)
        for k in list(range(24, 28)) + list(range(32, 36)):
            b[k] = bk[(bk.index(a[k]) + 1 + rng.randrange(25)) % 27]
        b = ''.join(b)
        ra = bytes(bk.index(c) + 1 for c in a)
        rb = bytes(bk.index(c) + 1 for c in b)
        ga = w.physical(stop, orient, 1, dm, ra, encrypt=True)[0]
        gb = w.physical(stop, orient, 1, dm, rb, encrypt=True)[0]
        assert ga[:24] == gb[:24]
        same = sum(ga[k] == gb[k] for k in list(range(28, 32)) + list(range(36, 49)))
        stats['pairs'] += 1
        stats['identical_rejoin_glyphs'] += same == 17
        stats['max_equal_glyphs_in_17'] = max(stats['max_equal_glyphs_in_17'], same)
    return stats


def main():
    t0 = time.time()
    rng = random.Random(717)
    res = {'generator': check_generator(), 'enumeration_L2_5_distinct': enumeration_check()}
    texts = w.kalevala()
    kws = list(w.literal_keywords())
    sample_kw = rng.sample(kws, 6)
    dirs = [('col:' + k, w.columnar(k)) for k in sample_kw[:3]] + [('mix:' + k, w.numericmix(k)) for k in sample_kw[3:]]
    parts = [w.ordered_partitions(L) for L in range(2, 9)]
    for L, part in zip(range(2, 9), parts):
        b = rng.choice(part)
        dirs.append(('blocks%d:%s' % (L, ''.join(map(str, b))), w.from_blocks(b)))
    res['directories_sampled'] = [d[0] for d in dirs]
    res['round_trips_EN_FI'] = round_trips(rng, texts, dirs)
    res['top_read_plants'] = top_and_width(rng, dirs)
    res['rejoin_prediction'] = rejoin_prediction(rng, texts, dirs)
    res['seconds'] = round(time.time() - t0, 2)
    (OUT / 'controls.json').write_text(json.dumps(res, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(res, ensure_ascii=False))


if __name__ == '__main__':
    main()
