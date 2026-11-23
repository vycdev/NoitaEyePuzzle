"""Compare the eager and stock ending sets against a literal card walk."""
from collections import Counter
from itertools import permutations, product
from pathlib import Path
import ctypes
import sys

from cu1651_checks import cases
from ef1662_ending import key_stream
from fm1577_common import awake, replay, write
from lg1603_worker import key_stream as stock_stream
from ls1649_checks import layout
from sm1645_checks import fingerprint, packet
from sm1645_prefix import restrict_worker


def shuffles():
    for label, alphabet, expected_empty in [('shuffle_empty', 1, True),
                                           ('shuffle_nonempty', 3, False)]:
        plant = packet(list(range(3)), [list(range(3)) for _ in range(alphabet)], [[0]*7])
        source = plant['ciphertext'][0]
        shuffled = source[:3] + [source[t] for t in (4, 3, 5, 6)]
        assert shuffled != source and Counter(shuffled[3:]) == Counter(source[3:])
        assert all(x != y for x, y in zip(shuffled, shuffled[1:]))
        yield label, plant | dict(crib=[[0]*3+[None]*4], ciphertext=[shuffled]), expected_empty


def literal_walk(query, q, moves):
    text = []
    readers = {site: x for x, site in enumerate(query['sites'])}
    for cipher, crib in zip(query['ciphertext'], query['crib'], strict=True):
        state = q
        body = []
        for glyph, known in zip(cipher, crib, strict=True):
            letter = readers.get(state.index(glyph))
            if letter is None or (known is not None and letter != known):
                return None
            body.append(letter)
            rotated = state[1:] + state[:1]
            state = tuple(rotated[j] for j in moves[letter])
        text.append(tuple(body))
    return tuple(text)


def literal_keys(query):
    n, a = query['n'], query['a']
    decks = list(permutations(range(n)))
    rows = [row for row in decks if sum(i != j for i, j in enumerate(row)) <= 4]
    keys = {}
    for q, *moves in product(decks, *([rows]*a)):
        text = literal_walk(query, q, moves)
        if text is not None:
            keys[q, tuple(moves)] = text
    return keys, len(decks)*len(rows)**a


def collect(stream, query, stop):
    keys = {}
    try:
        while awake() < stop:
            try:
                key = next(stream)
            except StopIteration as result:
                assert result.value == 'UNSAT'
                return keys
            assert replay(query, key, 'W4') == len(query['crib'])
            identity = fingerprint(key)
            assert identity not in keys
            keys[identity] = tuple(map(tuple, key['plaintext']))
        raise TimeoutError('Tiny suite exceeded the measured awake cap')
    finally:
        stream.close()


def check(output, stop):
    summary, details = {}, {}
    panel = [(label, query, label == 'late_contradiction') for label, query in cases()]
    for label, query, expected_empty in [*panel, *shuffles()]:
        case = layout(query)
        literal, count = literal_keys(query)
        metrics = {}
        eager = collect(key_stream(query, case, None, None, stop, 'eager', metrics.update,
                                   projection='key'), query, stop)
        stock = collect(stock_stream(query, case, None, None, stop, projection='key'), query, stop)
        assert eager == stock == literal, (label, len(eager), len(stock), len(literal))
        texts = set(eager.values())
        assert (not texts) == expected_empty
        eager_texts = collect(key_stream(query, case, None, None, stop, 'eager', lambda _: None),
                              query, stop)
        stock_texts = collect(stock_stream(query, case, None, None, stop), query, stop)
        assert len(eager_texts) == len(stock_texts) == len(texts)
        assert set(eager_texts.values()) == set(stock_texts.values()) == texts
        assert metrics['initial_pending_edges'] == metrics['remaining_deferred_edges'] == 0
        if label.startswith('shuffle'):
            assert metrics['original_deferred_edges'] > 0
        summary[label] = dict(legal_keys_enumerated=count, projected_keys=len(eager),
                              legal_endings=len(texts), eager_metrics=metrics)
        details[label] = dict(packet=query, endings=sorted(texts),
                              projected_witnesses=[dict(q=q, T=rows, plaintext=text)
                                                   for (q, rows), text in sorted(eager.items())])
    write(output.with_name('tiny_witnesses.json'), details)
    write(output, dict(status='PASS', cases=summary))


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, deadline = sys.argv[1:]
    path = Path(out)
    witnesses = path.with_name('tiny_witnesses.json')
    restrict_worker([path, path.with_suffix('.json.tmp'), witnesses, witnesses.with_suffix('.json.tmp')])
    check(path, float(deadline))
