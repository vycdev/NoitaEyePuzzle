"""Known-key controls only. All controls run before using the Eye packet."""
from itertools import product
from inputs703 import EN, FI, RANGES, Q_MODES, banks, orders, books, normalized_keyword
from machines import SELECTORS, prepare, decode, forward, render, encrypt_text, naming


def controls(decks):
    texts = books()
    count = events = mismatch = top = support = 0
    assert normalized_keyword('   a\u0308iTI  \t ÖÖ   ') == 'ÄITI ÖÖ'
    for w, mode in product(('KOLMISILMÄ', 'NOITANOITA', 'ABC_Ä4'*17, 'AAAA'), Q_MODES):
        for inv, g, d in banks(w, mode):
            ops = prepare(g, d)
            for sel, b, f, swap in product(SELECTORS, decks.values(), (1, 3), (0, 1)):
                frame = (b[74], 66, 5)[:f]
                args = (frame, b, swap, d, sel, len(w))
                def both(panels):
                    return decode((panels, panels), b, f, swap, ops, sel, len(w))

                for j, alpha in enumerate((EN, FI, FI)):
                    for mixed, order in enumerate(orders(w, alpha)):
                        assert naming(w, alpha, mixed) == order
                        sample = texts[int(j != 0)][50000:50137] + alpha
                        sample += sample[:30]*2
                        packet = encrypt_text(sample, w, mixed, j, *args)
                        assert all(x != y for x, y in zip(packet[f:], packet[f+1:]))
                        tt, ee, ss = both([packet])
                        assert render(tt[0], order, j) == sample
                        assert ee[0][j] == (len(sample), 255)
                        assert ss == (255, 255, 255, len(alpha))
                        events += len(sample)
                        count += 1
                        bad = next(r for r in range(1, 83) if r not in RANGES[j])
                        k = 17 + 83*mixed
                        fault = forward(*args, list(tt[0][:k]) + [bad])
                        assert fault[:-1] == packet[:f+k]
                        assert both([fault])[1][0][j] == (k, bad)
                        mismatch += 1
                held = frame[-1] if swap else b[0]
                assert both([frame + (held,)])[2] == (0, 0, 0, 0)
                hit = forward(*args, [23, 23, 1, 82])
                assert both([hit+(hit[-1],)])[2] == (0, 4, 0, 3)
                top += 2
                # A long prefix with a small support, then a late crossing on panel 2.
                a = forward(*args, [82, 31]*40 + list(range(1, 31)))
                z = forward(*args, range(1, 40))
                tr, er, fail = both([a, z, packet])
                assert fail == (1, 36, 37, 38)
                assert er[0][0] == (0, 82) and er[-1][2] == (len(sample), 255)
                support += 1
    return dict(known_texts=count, letters=events, wrong_slots=mismatch,
                top_faults=top, late_crossings_with_later_complete_panel=support)


if __name__ == '__main__':
    from inputs703 import deals
    print(controls(deals()))
