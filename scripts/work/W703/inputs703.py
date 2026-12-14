"""Public inputs, legacy helpers and independent representations for W703."""
import csv
import hashlib
import json
from pathlib import Path
import re
import string
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W703'
SOURCE = ROOT / 'results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl'
sys.path.insert(0, str(ROOT / 'scripts'))
from tier1_keyword_deck import normalized_keyword
from tier1_keyword_xgak import q_bank, Q_MODES, RANKS

PANELS = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
KEYS = [('east' if x[0] == 'E' else 'west') + x[1] for x in PANELS]
EN, FI = (string.ascii_uppercase + extra + ' ' for extra in ('', 'ÅÄÖ'))
RANGES = (tuple(range(1, 28)), tuple(range(1, 31)), RANKS)
assert RANKS == tuple(1 + 81 * j // 29 for j in range(30))
NAMES = ('EN27', 'FI30', 'spread')
P, S = 2147483647, 234899046


def save(name, value):
    data = json.dumps(value, ensure_ascii=False, separators=(',', ':')) + '\n'
    assert len(data.encode()) < 2**20
    (OUT / name).write_text(data, encoding='utf8')


def words():
    entries = {}
    with SOURCE.open(encoding='utf8') as stream:
        for index, line in enumerate(stream, 1):
            item = json.loads(line)
            for column, field in enumerate(('word', 'seed_spelling')):
                raw = item[field]
                w = normalized_keyword(raw)
                nfc = lambda s: unicodedata.normalize('NFC', s)
                assert w == ' '.join(nfc(nfc(raw).upper()).split())
                entries.setdefault(w, []).append((index, column))
    return entries


def orders(w, a):
    ordered = ''.join(dict.fromkeys(c for c in w + a if c in a))
    assert len(ordered) == len(a) and set(ordered) == set(a)
    return a, ordered


def books():
    out = []
    for a, code in ((EN, 'english_pg5186'), (FI, 'finnish_pg7000')):
        text = (ROOT / f'data/reference_texts/kalevala_{code}.txt').read_text('utf8')
        out.append(re.sub(f'[^{a[:-1]}]+', ' ', text.upper()))
    return out


def deals():
    ref = json.loads((ROOT / 'results/work/W671/deck.json').read_text())
    assert (ref['p'], ref['multiplier'], ref['initial_state']) == (P, 16807, S)
    decks, deck, where, s = {}, list(range(83)), list(range(83)), S
    for t, i in enumerate(range(82, 0, -1), 1):
        s = 16807 * s % P
        j = (i*s + P//2)//P
        assert (s, j) == (ref['raw_draws'][t-1], ref['j'][t-1])
        deck[i], deck[j] = deck[j], deck[i]
        # Independent jumps, rational rounding and tracking the slots of each label
        u = pow(16807, t, P) * S % P
        k = (2*u*i + P)//(2*P)
        assert (s, j) == (u, k)
        where = [i if x == k else k if x == i else x for x in where]
        assert [where[x] for x in deck] == list(range(83))
        if t in (9, 82):
            assert s == {9: 1465118639, 82: 278659395}[t]
            assert deck[74:] == ref['c0_by_id']
            decks['D9' if t == 9 else 'D'] = tuple(deck)
    assert deck == ref['deck'] and s == ref['state_after_shuffle']
    assert 16807*s % P == 1914101305
    return decks


def eyes(decks):
    data = ROOT / 'data/derived'
    msg = json.loads((data / 'messages.json').read_text())['messages']
    assert [msg[k]['engine_id'] for k in KEYS] == list(range(9))
    by_json = [tuple(msg[k]['values']) for k in KEYS]
    csv_rows = {k: [] for k in KEYS}
    with (data / 'trigrams.csv').open() as stream:
        for row in csv.DictReader(stream):
            cells = csv_rows[row['message']]
            assert int(row['index']) == len(cells)
            n = int(row['digits_base5'], 5)
            assert n == int(row['value']) and 0 <= n < 83
            cells.append(n)
    by_csv = [tuple(csv_rows[k]) for k in KEYS]
    assert by_json == by_csv and sum(map(len, by_csv)) == 1036
    for b in decks.values():
        assert b[74:] == tuple(m[0] for m in by_csv)
    return by_json, by_csv


def sorted_rows(w, mode):
    """Sort key/index pairs directly, no use of q_bank here."""
    for k in range(83):
        if mode == 'unicode_sort':
            cycled = (w * (1 + 164 // len(w)))[k:k+82]
            pairs = [(ch, j) for j, ch in enumerate(cycled, 1)]
        else:
            assert mode == 'sha256_sort'
            pairs = [(hashlib.sha256(f'{w}\0{k}\0{j}'.encode()).hexdigest(), j)
                     for j in range(1, 83)]
        yield tuple(i for _, i in sorted(pairs))


def inverse(q):
    dest = [0] * 83
    for target, source in enumerate(q, 1):
        dest[source] = target
    return tuple(dest[1:])


def banks(w, mode):
    primary = q_bank(w, mode)
    direct = tuple(sorted_rows(w, mode))
    assert primary == direct
    for inv in (False, True):
        gather = tuple(inverse(q) for q in primary) if inv else primary
        # Indexed by old slot, scatter destination is its sorted rank
        # for the supplied case, the sorted index itself for inverse.
        dest = direct if inv else tuple(tuple(q.index(j)+1 for j in range(1, 83)) for q in direct)
        for q, d in zip(gather, dest):
            assert all(d[k-1] == j for j, k in enumerate(q, 1))
        yield inv, gather, dest


def reset(b, prev, swap):
    deck = list(b)
    if swap:
        k = deck.index(prev)
        deck[0], deck[k] = deck[k], deck[0]
    return tuple(deck)
