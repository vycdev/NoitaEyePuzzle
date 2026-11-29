"""Supply fresh public-book practice plaintext to committed puzzle encoders."""

from collections import Counter
from pathlib import Path
from subprocess import run
from unittest.mock import patch
import json

from cz1759_model import prefix_lengths
from el1774_model import paired_moves
from ls1748_data import encode as tokenize
from nj1775_run import parse_body
import os2049_practice as old
from pl1988_model import Sheets
import tz2034_model
from oc2052_runtime import digest, read, verify

PUBLIC_PINS = Path('results/cipheronly_2000_20261128/PROTOCOL.json')
BOOKS = {'en': '1342', 'fi': '11940'}
SIZES = (4, 6, 8, 10, 12, 14, 16, 20, 24, 32)
CORE = {**{f'SEP{m}': f'Separator, {m} moved sites on space' for m in SIZES},
        'FREE16': '16 moved sites for each token (step 2034)',
        'W4': '4 moved sites except the ordinary anchor token (step 2049)',
        'W8': '8 moved sites except the ordinary anchor token (step 1774)',
        'L1249': 'Local even endpoint defect, identity anchor (step 1774)',
        'C0nd': 'Independent generic permutations per letter, universally zero doubles (step 1774)'}
JS = ['node', '--v8-pool-size=1', '--single-threaded', 'scripts/oc2052_families.cjs']


def book_pins():
    old = read(PUBLIC_PINS)['training_pins']
    return {lang: old[lang][i] for lang, i in BOOKS.items()}


def menu():
    result = run([*JS, 'menu'], text=True, capture_output=True, check=True, timeout=30)
    return {**CORE, **json.loads(result.stdout)}


class Practice(old.Practice):
    def __init__(self, phase, check):
        self.check = check
        self.frame = old.geometry()['frame']
        self.source = Sheets(self.frame, ())
        self.corpora = {}
        books = book_pins()
        verify(books.values())
        for lang, book in books.items():
            _, normalized = parse_body(Path(book['path']).read_text(encoding='utf-8-sig'))
            corpus = tokenize(normalized, old.SPACE + 1)
            a, b = (0, len(corpus)//2) if phase == 'calibration' else (len(corpus)//2, len(corpus))
            self.corpora[lang] = list(corpus[a:b])
        counts = {lang: Counter(corpus) for lang, corpus in self.corpora.items()}
        self.frequencies = {lang: [c[a] for a in range(old.SPACE + 1)] for lang, c in counts.items()}
        self.phase = phase

    def plaintext(self, lang, index):
        label = f'oc2052-v1/{self.phase}/prose/{lang}/{index}'
        corpus = self.corpora[lang]
        rows, offsets, retry = self.source.source(corpus, label, self.check)
        fragments = [digest(corpus[o:o+self.source.width]) for o in offsets]
        return dict(label=label, language=lang, index=index, book=BOOKS[lang],
                    plaintext=rows, offsets=offsets, fragments=fragments, retry=retry,
                    plaintext_sha256=digest(rows))

    def label(self, arm, parent):
        return f"{self.phase}/{arm}/{parent['language']}/{parent['index']}"

    def deck(self, arm, parent):
        label = self.label(arm, parent)
        plain = parent['plaintext']
        if arm.startswith('SEP'):
            # Inherit 2049's exact key law and manifest its independent labels.
            from el1774_model import universal_no_double
            from ws1993_cases import separator_key
            size = int(arm[3:])
            for rejected in range(1000):
                self.check()
                q, rows, readers = separator_key(old.seed(f'oc2052-v1/{label}/bank'),
                                                  old.seed(f'oc2052-v1/{label}/move/{rejected}'), size)
                if universal_no_double(rows[old.SPACE], old.SPACE, readers):
                    break
            else:
                raise RuntimeError(f'No legal Separator key for {label}')
            assert sum(a != b for a, b in enumerate(rows[old.SPACE])) == size
        elif arm == 'FREE16':
            with patch.object(tz2034_model, 'remaining', self.check):
                key, rejected = tz2034_model.deck_key(arm, f'oc2052-v1/{label}')
            q, rows, readers = (key[k] for k in ('q', 'moves', 'readers'))
        else:
            from nj1775_model import bank
            readers = bank('no-adjacent', old.seed(f'oc2052-v1/{label}/bank'))
            q, _, rows, _, rejected = paired_moves(arm, readers, readers,
                                                   old.seed(f'oc2052-v1/{label}/moves'), self.check)
        glyphs = self.encoded(plain, q, rows, readers)
        return dict(label=label, status='READY', glyphs=glyphs,
                    key_sha256=digest([q, rows, readers]), attempt=rejected)

    def alternative(self, arm, parents):
        self.check()
        jobs = [dict(label=self.label(arm, p), arm=arm, plaintext=p['plaintext'],
                     openings=self.source.forks, frequencies=self.frequencies[p['language']])
                for p in parents]
        result = run(JS, input=json.dumps(jobs), text=True, capture_output=True,
                     timeout=120, check=True)
        rows = json.loads(result.stdout)
        for job, row in zip(jobs, rows, strict=True):
            assert job['label'] == row['label']
            if row['status'] == 'READY':
                glyphs = row['glyphs']
                assert list(map(len, glyphs)) == self.frame['lengths']
                assert prefix_lengths(glyphs) == self.source.forks
                assert all(a != b for body in glyphs for a, b in zip(body, body[1:]))
                row['copy_windows_passed'] = sum(
                    old.canonical(glyphs[i][s:s+w]) == old.canonical(glyphs[j][t:t+w])
                    for i, s, j, t, w in self.frame['planted_windows'])
        return rows
