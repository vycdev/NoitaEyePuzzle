"""Public inputs, framing controls and W715/W739 adapters for W749."""
import ast
import hashlib
import json
from pathlib import Path
import sys
import unicodedata

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / 'scripts/work/W749'
OUT = ROOT / 'results/work/W749'
TMP = ROOT / 'generated/work_W749'
REG = ROOT / 'results/tier1_lore_prefix_cuts_20261015/LITERAL_BOOKS.jsonl'
sys.path[:0] = [str(ROOT / 'scripts'), str(SRC.parent / 'W715'), str(SRC.parent / 'W739')]
from tier1_keyword_deck import normalized_keyword
import w715lib as L
import replay715 as I
import w739lib as V

ALPH = L.RENDER
CELLS = L.cells(L.decks())


def save(stem, data):
    raw = json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n'
    assert len(raw.encode()) < 2**20
    (OUT / (stem + '.json')).write_text(raw, encoding='utf8')


def registry():
    origins = {}
    for n, line in enumerate(REG.read_text(encoding='utf8').splitlines(), 1):
        obj = json.loads(line)
        for i, field in enumerate(('word', 'seed_spelling')):
            raw = obj[field]
            if not raw.strip():
                continue
            w = normalized_keyword(raw)
            normalize = lambda t: unicodedata.normalize('NFC', t)
            assert w == ' '.join(normalize(normalize(raw).upper()).split())
            origins.setdefault(w, []).append((n, i))
    return origins


def clock(w):
    return [ord(w[j % len(w)]) % 82 for j in range(33)]


def naming(w, alpha):
    order = ''.join(dict.fromkeys(c for c in w + alpha if c in alpha))
    return [82 * order.index(c) // len(alpha) for c in alpha]


def machine(c):
    return I.Machine(c.B, c.stop, c.upd, c.zmode)


def books():
    corpus = [L.norm_text(ROOT / ('data/reference_texts/kalevala_' + stem + '.txt'), a)
            for a, stem in [(27, 'english_pg5186'), (30, 'finnish_pg7000')]]
    for a,t in zip((27,30),corpus):
        if t[-1]==a-1:
            t.pop()
    return corpus


def trace_rules():
    # The system Python lacks numpy. Take only the pure Python SD/M functions.
    path = SRC.parent / 'W721/w721lib.py'
    module = ast.parse(path.read_text())
    module.body = [f for f in module.body if isinstance(f, ast.FunctionDef)
                   and f.name in ('y_sd', 'y_machine', 'enc_sd', 'enc_machine')]
    funcs = {'N':83}
    exec(compile(module, str(path), 'exec'), funcs)
    return funcs


def inputs():
    wires = L.load()
    ref = json.loads((ROOT / 'results/work/W671/deck.json').read_text())
    assert (ref['p'], ref['multiplier'], ref['initial_state']) == (L.P, L.G, L.S)
    assert ref['c0_by_id'] == L.C0
    for i, length in [(0, 24), (6, 20)]:
        assert all(w[1:1+length] == wires[i][1:1+length] for w in wires[i:i+3])
        assert len({w[1+length] for w in wires[i:i+3]}) > 1
    d = list(range(83))
    for j in range(1, 83):
        s = pow(L.G, j, L.P) * L.S % L.P
        m = 83-j
        t = (2*s*m+L.P)//(2*L.P)
        assert s == ref['raw_draws'][j-1] and t == ref['j'][j-1]
        d[t], d[m] = d[m], d[t]
        if j in (9, 82):
            assert (d, s) == L.build(j) == I.deck(j)
    assert d == ref['deck'] and s == ref['state_after_shuffle']
    assert I.step(s) == 1914101305
    funcs = trace_rules()
    audit = {}
    for name, b in L.decks().items():
        for start in [1, 3]:
            for tag in ['SD', 'U0', 'U1']:
                ok = []
                for w in wires:
                    if tag == 'SD':
                        tr, fail = funcs['y_sd'](b, w, start)
                        rec = funcs['enc_sd'](b, tr, start, w[:start])
                        prev = b[0] if start == 1 else w[2]
                        assert tr == [b.index(c) - (b.index(g) < b.index(c))
                                      for c,g in zip(w[start:], [prev]+w[start:-1])]
                    else:
                        f = ('F2' if start == 3 else 'F3') + tag
                        tr, fail = funcs['y_machine'](b, w, f)
                        rec = funcs['enc_machine'](b, tr, f, w[:start])
                    assert fail is None and w == rec
                    ok.extend(tr)
                audit[f'{name}/c{start}/{tag}'] = hashlib.sha256(bytes(ok)).hexdigest()
    return wires, audit


def emit(f, c, seqs, prev, W=32):
    """Send raw glyphs plus primary triangular table.  Negative codes denote a zero fault."""
    assert prev in c.B and max(map(len, seqs)) <= 200
    print(c.NL, W, c.stop, int(c.upd=='mul'), int(c.zmode=='sl'), prev, len(seqs), file=f)
    print(*c.B, file=f)
    for seq in seqs:
        print(len(seq), *seq, file=f)
        for row in V.table(c, seq, prev, W, len(seq)):
            print(*(a if ok else -a-1 for a,ok in row), file=f)


def prepare(wires, words, path):
    with path.open('w') as f:
        print(len(CELLS), len(words), file=f)
        for w in words:
            print(len(w), *map(ord,w), file=f)
        for cell in CELLS:
            prev = cell.frame_split(wires[0])[2]
            seqs = [cell.frame_split(w)[1] for w in wires]
            emit(f, cell, seqs, prev)
