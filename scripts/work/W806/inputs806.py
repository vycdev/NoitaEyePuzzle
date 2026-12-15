"""Public inputs. W742 common.py's checks adapted to avoid loading its W742-specific library."""
import csv
import hashlib
import json
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'results/work/W806'
TMP = ROOT / 'generated/work_W806'
sys.path[:0] = [str(HERE.parent / p) for p in ('W709', 'W743')]
import w709lib as W
import plants743 as P
import w743indep as I
import w743lib as L  # Re-export the physical encoder for all practice checks.

assert __debug__
ALPHA = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '
STATES = {'D9': 1465118639, 'D82': 278659395, 'D83': 1914101305}
STAGES = ((24, 20), (40, 40), (64, 64))


def digest(data):
    return hashlib.sha256(data).hexdigest()


def save(file, obj):
    data = (json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '\n').encode()
    assert len(data) < 1048576
    (OUT / file).write_bytes(data)


def rng(arm):
    return random.Random('W806/' + arm)


def source():
    path = ROOT / 'data/reference_texts/kalevala_finnish_pg7000.txt'
    assert path == W.dpath(path.name) == P.w711lib.src('kal_fi.txt')
    raw = path.read_text(encoding='utf-8')
    text = re.sub('[^A-ZÅÄÖ]+', ' ', unicodedata.normalize('NFC', raw).upper()).strip()
    assert text == W.normalize_text(raw, ALPHA) == P.text('FI')
    data = bytes(map(ALPHA.index, text))
    starts = [i for i in range(len(data)-63) if i == 0 or data[i-1] == 29]
    assert starts == [m.start() for m in re.finditer(r'\S+', text) if m.start()+64 <= len(text)]
    book = W.allocation(1, 83, 'group')
    sizes = tuple(book.count(c) for c in ALPHA)
    assert sorted(sizes, reverse=True) == P.profile_sizes('PG-FI30', rng('allocation'))[0]
    # Independent largest-remainder calculation uses raw uppercase space counts.
    freq = Counter(raw.upper())
    denom = sum(freq[c] for c in ALPHA)
    base = [1 + (53 * freq[c]) // denom for c in ALPHA]
    for x in sorted(range(30), key=lambda x: -(53 * freq[ALPHA[x]] % denom))[:83-sum(base)]:
        base[x] += 1
    assert tuple(base) == sizes and sum(sizes) == 83
    info = dict(raw_sha256=digest(path.read_bytes()), normalized_sha256=digest(text.encode()),
                lengths=[len(text), len(starts)], last=starts[-1], sizes=dict(zip(ALPHA, sizes)),
                distinct64=len({data[i:i+64] for i in starts}))
    return data, starts, sizes, info


def eyes():
    paths = {}
    for f in ('messages.json', 'trigrams.csv', 'W671_deck.json'):
        assert W.dpath(f) == ROOT/W.REPO_PATHS[f]
        paths[W.REPO_PATHS[f]] = digest(W.dpath(f).read_bytes())
    rows = W.load_wires()
    assert rows == I.load()
    copy = [[] for _ in range(9)]
    with W.dpath('trigrams.csv').open() as f:
        for record in csv.DictReader(f):
            a, b, c = map(int, record['digits_base5'])
            out = copy[W.NAMES.index(record['message'])]
            assert len(out) == int(record['index'])
            out.append(25*a + 5*b + c)
    assert copy == rows
    ref = json.loads(W.dpath('W671_deck.json').read_text())
    assert (ref['p'], ref['initial_state'], ref['multiplier']) == (2147483647, 234899046, 16807)
    B = list(range(83))
    decks = {}
    for j in range(1,84):
        s = 234899046 * pow(16807,j,2147483647) % 2147483647
        i = 83-j
        k = (i*s+1073741823)//2147483647
        if i:
            assert ref['raw_draws'][j-1] == s and ref['j'][j-1] == k
        B[i], B[k] = B[k], B[i]
        if j in (9,82,83):
            d = 'D'+str(j)
            assert B[74:] == [row[0] for row in rows] == ref['c0_by_id']
            assert s == STATES[d] and tuple(B) == W.decks()['D9' if j==9 else 'D']
            decks[d] = (B.copy(),s)
    assert B == ref['deck'] and decks == I.starts()
    assert all(row[1:3] == [66,5] for row in rows)
    for i, t in ((0,24), (6,20)):
        assert len({tuple(row[1:t+1]) for row in rows[i:i+3]}) == 1
        assert len({row[t+1] for row in rows[i:i+3]}) == 3
    return rows, decks, dict(files=paths, lengths=list(map(len,rows)), states=STATES,
                             prefix_checks=[24,20], tail=B[74:])


def packets(rows, decks):
    yield 'eyes', rows, decks
    for i in range(8):
        relabel = list(range(83))
        rng('labels/'+str(i)).shuffle(relabel)
        yield 'labels'+str(i), [[r[0]]+[relabel[c] for c in r[1:]] for r in rows], decks
    for i in range(8):
        idx = list(range(74))
        rng('head/'+str(i)).shuffle(idx)
        packet = {d: ([B[j] for j in idx]+B[74:],s) for d,(B,s) in decks.items()}
        yield 'head'+str(i), rows, packet


def slots(rows,B,frame):
    pos = {v:i for i,v in enumerate(B)}
    g = -1 if frame == 1 else pos[rows[0][2]]
    assert frame == 1 or rows[0][2] == rows[6][2]
    cards = tuple(bytes(pos[v] for v in rows[i][frame:frame+64]) for i in (0,6))
    for k,i in enumerate((0,6)):
        assert [B[v] for v in cards[k]] == rows[i][frame:frame+64]
        assert len(cards[k]) == 64 and cards[k][0] != g
    return cards, g
