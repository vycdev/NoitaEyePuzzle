"""Generate copy-constrained Noita puzzle sheets with variable deck moves."""

from hashlib import sha256
from itertools import pairwise
from random import Random

from cd1917_intake import encode as independent_encrypt
from el1774_model import universal_no_double
from fm1577_common import decrypt, encrypt
from ls1748_data import encode as tokens
from nj1775_model import bank
from nj1775_run import parse_body
from ra1941_model import derangement
from sp2027_model import edges, prefix_edges
from wl2011_cases import draw_source, source_parts, validate_sheet

from tz2034_replay import TIES
from tz2034_runtime import ROOT, read, remaining, verified_json

N, SPACE = 83, 26
SIZES = (6, 11, 16, 24, 32)
SEPARATOR = tuple(f'SEP{n}' for n in SIZES)
ARMS = (*SEPARATOR, 'FREE16', 'RANDREL')
PROTOCOL = ROOT / 'results/cipheronly_2000_20261128/PROTOCOL.json'
LAYOUT = ROOT / 'results/windowlegal_2011_20261128/EYE_LAYOUT.json'


def seed(label):
    return int.from_bytes(sha256(f'tz2034-v1/{label}'.encode()).digest()[:16], 'big')


def layout():
    tree = read(LAYOUT)
    ties = read(TIES)
    for key in ('opening_tree', 'opening_pairs'):
        assert tree[key] == ties[key]
    return dict(n=N, lengths=tree['lengths'], opening_tree=ties['opening_tree'],
                opening_pairs=ties['opening_pairs'], windows=ties['trim_windows'])


def book_specs():
    protocol = read(PROTOCOL)
    return {lang: protocol['plant_specs'][edition]
            for lang, edition in protocol['plant_books']['pilot'].items()}


def books(specs, phase):
    result = {}
    quarter = {'intake': 0, 'pilot': 1, 'fresh': 2}[phase]
    for lang, spec in specs.items():
        verified_json(spec['raw'], decode=False)
        raw_path = ROOT / spec['raw']['path']
        prose = parse_body(raw_path.read_text(encoding='utf-8-sig'))[1]
        assert sha256(prose.encode()).hexdigest() == spec['normalized_sha256']
        low, high = len(prose) * quarter // 4, len(prose) * (quarter + 1) // 4
        result[lang] = list(tokens(prose[low:high], SPACE + 1))
    return result


def deck_key(arm, label):
    size = int(arm[3:]) if arm in SEPARATOR else 16
    readers = bank('no-adjacent', seed(f'{label}/bank'))
    reset = Random(seed(f'{label}/reset')).sample(range(N), N)
    identity = list(range(N))
    moves, rejects = [], []
    for a in range(SPACE + 1):
        if a != SPACE and arm != 'FREE16':
            row, retry = identity.copy(), 0
        else:
            rng = Random(seed(f'{label}/move/{a}'))
            for retry in range(1000):
                remaining()
                row = derangement(rng, rng.sample(range(N), size))
                if universal_no_double(row, a, readers):
                    break
            else:
                raise RuntimeError(f'No-double row rejection limit for {label}, token {a}')
        assert sorted(row) == identity
        assert sum(x != y for x, y in enumerate(row)) == (size if a == SPACE or arm == 'FREE16' else 0)
        assert universal_no_double(row, a, readers)
        moves.append(row)
        rejects.append(retry)
    return dict(q=reset, moves=moves, readers=readers, shared_advance=1), rejects


def bijective(chart):
    return len(set(chart)) == len({a for a, _ in chart}) == len({b for _, b in chart})


def random_charts(cipher, windows, label):
    observed = sorted({a for row in cipher for a in row})
    charts, perms = [], []
    for w, (i, s, j, t, width) in enumerate(windows):
        rng = Random(seed(f'{label}/null-window/{w + 1}'))
        permutation = dict(zip(observed, rng.sample(observed, len(observed)), strict=True))
        chart = list(zip(cipher[i][s:s + width],
                         (permutation[a] for a in cipher[j][t:t + width]), strict=True))
        assert bijective(chart)
        charts.append(chart)
        perms.append([permutation[a] for a in observed])
    return charts, dict(observed=observed, right_label_permutations=perms)


class Generator:
    def __init__(self, phase, specs):
        self.phase = phase
        self.layout = layout()
        self.corpora = books(specs, phase)
        self.parts = source_parts(self.layout)
        self.copy_edges = edges(self.layout['windows'])
        assert len(self.copy_edges) == 246 and len(self.layout['windows']) == 18
        self.prefix_edges = prefix_edges(self.layout['opening_pairs'])

    def sheet(self, arm, lang, index):
        label = f'{self.phase}/{arm}/{lang}{index}'
        plain, source = draw_source(self.layout, self.corpora[lang], f'tz2034-v1/{label}', self.parts)
        key, rejected = deck_key(arm, label)
        reset, rows, sites = (key[k] for k in ('q', 'moves', 'readers'))
        cipher = encrypt(plain, reset, rows, sites)
        replay = decrypt(cipher, reset, rows, sites)
        assert replay == plain and independent_encrypt(sites, reset, rows, replay) == cipher
        patterns = validate_sheet(self.layout, cipher)
        assert len(patterns) == 18
        assert all(plain[i][s] == plain[j][t] for (i, s), (j, t) in self.prefix_edges + self.copy_edges)
        assert not any(a == b for row in cipher for a, b in pairwise(row))
        assert len({a for row in cipher for a in row}) == N
        null_charts, null_key = (random_charts(cipher, self.layout['windows'], label)
                                 if arm == 'RANDREL' else (None, None))
        return dict(label=label, arm=arm, language=lang, plaintext=plain, ciphertext=cipher,
                    known_key=key, source=source, row_rejections=rejected, null_charts=null_charts,
                    null_key=null_key, checks=dict(cells=sum(map(len, cipher)), roundtrip=True,
                        copy_windows=len(patterns), copy_pairs=len(self.copy_edges),
                        prefix_pairs=len(self.prefix_edges), doubles=0))
