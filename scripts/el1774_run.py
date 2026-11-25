"""Freeze, generate, and grade the one-worker EYELIKE practice comparison."""
import csv
from functools import cache
from hashlib import sha256
from itertools import product
import json
import os
from random import Random
import re
from shutil import disk_usage
import subprocess
import sys
from time import process_time
import unicodedata

from ft1578_runtime import ROOT, awake, pin, read, utc, verify, write
from cz1759_sources import normalize
from el1774_model import (DEPTH, FEATURES, LANGUAGES, LAWS, LAYOUTS, Practice, banks, measure,
                         paired_moves, verify_archive_predicates)

OUT = ROOT / 'results/eyelike_1774_20261125'
WORK = ROOT / 'generated/eyelike_1774'
FRAME = ROOT / 'results/commtrim_1761_20261125/PROTOCOL.json'
OLD_RESET = ROOT / 'results/resetname_1770_20261125'
OLD_READERS = ROOT / 'results/readerset_1771_20261125'
OLD_FLAT = ROOT / 'results/easyplant360_1561_20261121/PERCENTILES.csv'
BOOKS = ROOT / 'results/lateflat_1659_20261123/PROTOCOL.json'
COUNT = {'pilot': 10, 'main': 60}
FORMS = ('raw', 'conditioned')
EYE_VALUES = dict(doubles=0, flatness=0.9981541438144013, empty_domains=9)
LEGACY = (
    'cz1759_packets.py', 'cz1760_packets.py', 'cz1759_model.py', 'cz1759_sources.py',
    'cr1413_common.py', 'eg1279_generator.py', 'jp1746_model.py', 'ls1748_data.py',
    'fm1577_common.py', 'ft1578_runtime.py', 'rn1770_audit.py', 'rn1770_measure.py',
    'rr1769_measure.py', 'tq1283_common.py', 'wd1259_model.py', 'rs1771_practice.py',
    'ep1561_features.py',
)


@cache
def start():
    return read(OUT / 'START.json')


def tick():
    elapsed = awake() - start()['start_awake']
    if not 0 <= elapsed < start()['hard_awake_seconds']:
        raise TimeoutError(f'EYELIKE at {elapsed:.3f} awake seconds')
    return round(elapsed, 3)


def record(name, **fields):
    target = OUT / f'{name}.json'
    if target.exists():
        raise FileExistsError(target)
    row = dict(utc=utc(), awake_seconds=tick(), cpu_seconds=round(process_time(), 3), **fields)
    write(target, row)
    print(f'{name}: {row["status"]} at {row["awake_seconds"]} awake seconds', flush=True)
    return row


def begin(stage):
    return record(f'{stage}_START', status='RUNNING', free_bytes=disk_usage(ROOT).free)


def git(*args):
    return subprocess.check_output(['git', '-c', 'pack.threads=1', *args], cwd=ROOT, timeout=45)


def seed(label):
    return int.from_bytes(sha256(f'EYELIKE_1774/{label}'.encode()).digest()[:8], 'big')


def rows_digest(rows):
    return sha256(bytes(x for row in rows for x in row)).hexdigest()


def tag_title(title):
    return ''.join(c for c in unicodedata.normalize('NFKD', title.casefold()) if c.isalnum())


def selected_books():
    reset = read(OLD_RESET / 'PROTOCOL.json')['books']
    readers = read(OLD_READERS / 'PROTOCOL.json')['books']
    reserved = [*reset.values(), *(b for fold in readers.values() for b in fold.values())]
    fields = ('id', 'title', 'raw_sha256', 'space_fold_sha256')

    def identity(book):
        return dict(id=int(str(book['id']).split(':')[-1]), title=tag_title(book['title']),
                    raw_sha256=book['raw']['sha256'],
                    space_fold_sha256=book.get('space_fold_sha256', book['normalized_sha256']))

    books, bodies = {}, {}
    for language, specs in read(BOOKS)['books'].items():
        for index, spec in enumerate(specs):
            tick()
            src = ROOT / spec['raw']['path']
            dst = WORK / 'sources' / f'pg{spec["work"]}.txt'
            if dst.exists():
                verify(spec['raw'], dst)
            else:
                if src.exists():
                    payload = src.read_bytes()
                else:
                    from urllib.request import urlopen
                    with urlopen(spec['fetch_url'], timeout=25) as response:
                        payload = response.read(spec['raw']['bytes'] + 1)
                assert len(payload) == spec['raw']['bytes']
                assert sha256(payload).hexdigest() == spec['raw']['sha256']
                dst.write_bytes(payload)
            raw = dst.read_text(encoding='utf-8-sig')
            header, body, _ = re.split(r'^\*\*\*[ \t]*(?:START|END) OF [^\n]+\*\*\*[ \t]*$',
                                       raw, maxsplit=2, flags=re.M)
            actual = re.search(r'^Language:\s*(\w+)', header, re.M)
            if actual:
                assert actual[1] == spec['language']
            plain = normalize(body)
            book = dict(id=spec['work'], title=spec['title'], author=spec['author'], language=language,
                        edition=spec['catalog'], fetch_url=spec['fetch_url'], raw=pin(dst),
                        normalized_chars=len(plain), normalized_sha256=sha256(plain.encode()).hexdigest(),
                        source_pin=spec['raw'])
            key = identity(book)
            assert all(key[field] != identity(old)[field] for old in reserved for field in fields)
            books[f'{language}{index}'] = book
            bodies[book['id']] = plain
    assert set(books) == {f'{lang}{index}' for lang in LANGUAGES for index in range(2)}
    return books, bodies, sorted({identity(book)['id'] for book in reserved})


def draw(practice, text, label, law, layout, controls=False):
    bank_seed, key_seed = seed(f'{label}/bank'), seed(f'{label}/{law}/{layout}/key')
    raw_bank, fixed_bank, bank_rejects = banks(layout, bank_seed, tick)
    reset, raw_rows, fixed_rows, raw_bad_rows, row_rejects = paired_moves(
        law, raw_bank, fixed_bank, key_seed, tick)
    results = {}
    for form, readers, moves in zip(FORMS, (raw_bank, fixed_bank), (raw_rows, fixed_rows), strict=True):
        cipher = practice.replay(text, reset, moves, readers)
        stats, nodes = measure(cipher, check_domains=controls)
        assert nodes == 69
        if form == 'conditioned':
            assert stats['doubles'] == 0
            if controls:
                verify_archive_predicates(law, reset, moves, readers)
        else:
            # The same pair condition predicts all observed adjacent repeats.
            predicted = sum((moves[a][readers[b]] + 1) % len(reset) == readers[a]
                            for body in text for a, b in zip(body, body[1:]))
            assert stats['doubles'] == predicted
        results[form] = dict(**stats, ciphertext_sha256=rows_digest(cipher))
    return dict(law=law, layout=layout, key_seed=key_seed, bank_seed=bank_seed,
                raw_bad_rows=raw_bad_rows, bank_rejects=bank_rejects, row_rejects=row_rejects,
                **results)


def stage0():
    tick()
    baseline = start()['baseline_commit']
    frame = read(FRAME)['framing']
    eye_spec = read(OLD_RESET / 'PROTOCOL.json')['eye']
    archived_empty = read(OLD_RESET / 'STAGE3.json')['counts']
    with OLD_FLAT.open() as stream:
        archived_flat = next(float(row['eye_value']) for row in csv.DictReader(stream)
                             if row['feature'] == 'glyph_flatness' and row['control_cards'] == '83')
    eye = json.loads(git('show', f'{baseline}:{eye_spec["path"]}'))['messages']
    cipher = [eye[name]['values'][1:] for name in eye_spec['names']]
    replay, nodes = measure(cipher, check_domains=True)
    pairs = sum(len(body) - 1 for body in cipher)
    if (replay != EYE_VALUES or archived_flat != replay['flatness']
            or archived_empty['empty'] != replay['empty_domains'] or nodes != archived_empty['trie_emissions']
            or list(map(len, cipher)) != frame['lengths'] or pairs != 1018):
        record('STAGE0', status='REPLAY_MISMATCH', replay=replay, adjacent_pairs=pairs, trie_nodes=nodes)
        return
    old_books = read(OLD_RESET / 'PROTOCOL.json')['books']
    from cz1759_sources import read_body

    books = [old_books[f'{lang}0'] for lang in LANGUAGES]
    bodies = {}
    for book in books:
        verify(book['raw'])
        bodies[book['id']] = read_body(book)
    practice = Practice(frame, bodies)
    controls = []
    for book in books:
        label = f'control/{book["language"]}'
        text, _ = practice.source(book, seed(f'{label}/text'))
        for law, layout in product(LAWS, LAYOUTS):
            controls.append(dict(language=book['language'], book=book['id'],
                                 **draw(practice, text, label, law, layout, controls=True)))
    record('STAGE0', status='PASS', previous_joint_test_found=False, ledger_commit=baseline,
           ledger_review={
               'notes/IDEAS.md': 'EASYPLANT360 and late-flat screens use frequency measures.',
               'data/research-map.json': 'RESETNAME is an early-domain study.',
               'notes/EYE_FACTS.md': '2/66/77 report separate values; 78 rechecks the cutoff. '
                                     '61–65 are the closed return-count line.',
           },
           eye=replay, eye_path=eye_spec['path'], eye_reads=1, adjacent_pairs=pairs, trie_nodes=nodes,
           control_pairs=controls, roundtrip_bodies=len(controls)*len(FORMS)*9, fresh_trial_draws=0)


def freeze():
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    if not (OUT / 'STAGE1_START.json').exists():
        begin('STAGE1')
    books, _, reserved = selected_books()
    record('PROTOCOL', status='FROZEN', workers=1, python=sys.version.split()[0],
           stage0=pin(OUT / 'STAGE0.json'), start=pin(OUT / 'START.json'),
           dependencies=[pin(path) for path in (FRAME, BOOKS, *(ROOT / 'scripts' / name
                         for name in (*LEGACY, 'el1774_run.py', 'el1774_model.py')))],
           cards=83, readers=27, floor=list(range(0, 79, 3)), empty_domain_window=DEPTH,
           laws=LAWS, layouts=LAYOUTS, languages=LANGUAGES, trials_per_cell=COUNT,
           source='1771 middle-half A27 prose, nine body lengths, five opening splits, and 18 copy '
                  'windows. Alternate two works per language by ordinal. One source shared across '
                  'all eight law/layout cells for a given ordinal.',
           book_origin=BOOKS.relative_to(ROOT).as_posix(), books=books,
           excluded_1770_1771_book_ids=reserved,
           seeds='First unsigned big-endian 64 bits of SHA256(EYELIKE_1774/<label>). '
                 'Label is <pilot|main>/<language>/<ordinal> plus /text, /bank or /<law>/<layout>/key. '
                 'Random bank shared across laws at an ordinal. Moves and reset independent by cell.',
           move_priors='L1249 uniform even endpoint defect 0 or 2. W4/W8 exact support size and '
                       'uniform derangement. These three pin letter 0 to identity. C0nd before '
                       'conditioning uses independent uniform permutations for all 27 rows. '
                       'All use the same emit then +1 advance then letter move update.',
           raw='Use the first uniform ordered 27-site bank in random layout, and first proposal '
               'for every move. Never reject or repair a raw draw. All three primary statistics '
               'come from these same unconditioned packets.',
           conditioned='Paired supplemental practice view. Random bank rejects candidates whose '
                       'first reader has its predecessor in the bank as in 1771. Keep the first '
                       'proposal of each row if legal for that bank, otherwise resample that row '
                       'until legal. The universally no-double rule is U_a(r_b) != r_a for all a,b. '
                       'Use the same prose and reset. Report raw packet all-pair failure and '
                       'observed double proportions, and candidate bank and move rejection rates.',
           statistics={
               'doubles': 'All within-body adjacent equalities over 1,018 pairs, including shared openings.',
               'flatness': 'Fact 66 normalized Simpson with denominator 83 and 1,027 glyphs.',
               'empty_domains': 'Fact 77 strict 18-position empty domains. Deduplicate shared '
                                'prefix nodes, restrict repeated glyphs using the fixed floor '
                                'grid for every packet including random-bank trials.',
           },
           eye=EYE_VALUES, eye_reuse='Stage 0 scalars only; no further Eye dataset read.',
           intervals='Linear empirical percentiles at 1/50/99%; inclusive endpoints. Eye '
                     'percentiles are empirical midranks. Report raw/conditioned forms separately.',
           pilot='Compare raw floor L1249 and floor C0nd in each language using linear central '
                 '80% intervals. Advance if at least one statistic has strictly non-overlapping '
                 'intervals in at least one language. Otherwise stop after pilot.',
           decision='Per raw law/layout/language, require >=2% raw zero doubles and Eye flatness '
                    'and empties inside the respective central 98% intervals. Call not Eye-like '
                    'only when the same statistic is incompatible in both languages. Supply '
                    'the conditioned practice view as descriptive with the same interval summaries. '
                    'Exclude pilot from main. These are three separate marginal checks.',
           no_recovery_fit=True, hard_awake_seconds=start()['hard_awake_seconds'])


def pushed_protocol():
    path = OUT / 'PROTOCOL.json'
    rel = path.relative_to(ROOT).as_posix()
    freeze_commit = git('log', '-1', '--format=%H', '--', rel).decode().strip()
    if not freeze_commit or git('show', f'{freeze_commit}:{rel}') != path.read_bytes():
        raise RuntimeError('Freeze is missing or differs from the committed protocol')
    if subprocess.run(['git', 'merge-base', '--is-ancestor', freeze_commit, 'origin/main'],
                      cwd=ROOT, timeout=45).returncode != 0:
        raise RuntimeError('Freeze is not on origin/main')
    data = read(path)
    for dependency in data['dependencies']:
        verify(dependency)
    return data, freeze_commit


def quantile(values, pct):
    ordered = sorted(values)
    lower, rest = divmod((len(ordered) - 1) * pct, 100)
    if rest == 0:
        return ordered[lower]
    return ordered[lower] + (ordered[lower + 1] - ordered[lower]) * rest / 100


def summarize(rows, eye, form):
    summary = {}
    for feature in FEATURES:
        values = [row[form][feature] for row in rows]
        observed = eye[feature]
        less, equal = sum(x < observed for x in values), values.count(observed)
        interval = [quantile(values, 1), quantile(values, 99)]
        compatible = (50*equal >= len(rows) if feature == 'doubles' else
                      interval[0] <= observed <= interval[1])
        summary[feature] = dict(median=quantile(values, 50), central98=interval,
                                central80=[quantile(values, 10), quantile(values, 90)],
                                eye=observed, eye_percentile=100*(less + equal/2)/len(rows),
                                below_eye=less, equal_eye=equal, compatible=compatible)
    return summary


def analyze(rows, eye):
    cells = {}
    for law, layout, lang in product(LAWS, LAYOUTS, LANGUAGES):
        cell = [row for row in rows if (row['law'], row['layout'], row['language']) == (law, layout, lang)]
        assert cell
        bank_rejects = sum(row['bank_rejects'] for row in cell)
        row_rejects = sum(row['row_rejects'] for row in cell)
        cells[f'{law}/{layout}/{lang}'] = dict(
            n=len(cell), raw_zero=sum(row['raw']['doubles'] == 0 for row in cell),
            raw_universal_fail=sum(row['raw_bad_rows'] > 0 for row in cell),
            raw_forbidden_pairs_on_used_text=sum(row['raw']['doubles'] for row in cell),
            adjacent_pairs=1018 * len(cell), first_bank_rejected=sum(row['bank_rejects'] > 0 for row in cell),
            conditioned_bank_rejects=bank_rejects,
            conditioned_bank_proposals=bank_rejects + len(cell) if layout == 'random' else 0,
            conditioned_row_rejects=row_rejects,
            conditioned_row_proposals=row_rejects + (27 if law == 'C0nd' else 26) * len(cell),
            **{form: summarize(cell, eye, form) for form in FORMS})
    return cells


def generate(fold, frozen, output=None):
    books, bodies, reserved = selected_books()
    assert books == frozen['books'] and reserved == frozen['excluded_1770_1771_book_ids']
    practice = Practice(read(FRAME)['framing'], bodies)
    source_hashes, key_seeds, cipher_hashes = set(), set(), set()
    rows = []
    for language, ordinal in product(LANGUAGES, range(COUNT[fold])):
        tick()
        label = f'{fold}/{language}/{ordinal}'
        text_seed = seed(f'{label}/text')
        book = books[f'{language}{ordinal % 2}']
        text, offsets = practice.source(book, text_seed)
        text_hash = rows_digest(text)
        assert text_hash not in source_hashes
        source_hashes.add(text_hash)
        for law, layout in product(LAWS, LAYOUTS):
            tick()
            summary = draw(practice, text, label, law, layout)
            assert summary['key_seed'] not in key_seeds
            key_seeds.add(summary['key_seed'])
            cipher_hash = summary['raw']['ciphertext_sha256']
            assert cipher_hash not in cipher_hashes
            cipher_hashes.add(cipher_hash)
            rows.append(dict(language=language, ordinal=ordinal, book=book['id'],
                             text_seed=text_seed, text_sha256=text_hash, offsets=offsets, **summary))
    if output is not None:
        with output.open('x') as stream:
            stream.writelines(json.dumps(row, sort_keys=True, separators=(',', ':')) + '\n' for row in rows)
    return rows


def read_rows(path):
    with path.open() as stream:
        return [json.loads(line) for line in stream]


def pilot():
    tick()
    frozen, freeze_commit = pushed_protocol()
    rows_path = WORK / 'PILOT_ROWS.jsonl'
    rows = generate('pilot', frozen, rows_path)
    cells = analyze(rows, frozen['eye'])
    separation = {}
    for lang in LANGUAGES:
        narrow = cells[f'L1249/floor/{lang}']['raw']
        free = cells[f'C0nd/floor/{lang}']['raw']
        separation[lang] = [feature for feature in FEATURES if
                            min(narrow[feature]['central80'][1], free[feature]['central80'][1]) <
                            max(narrow[feature]['central80'][0], free[feature]['central80'][0])]
    record('STAGE1', status='PASS' if any(separation.values()) else 'POWER_STOP',
           freeze_commit=freeze_commit, separating_features=separation, cells=cells,
           scores=pin(rows_path), trials=len(rows), roundtrip_characters=len(rows)*len(FORMS)*1027)


def main():
    begin('STAGE2')
    prior = read(OUT / 'STAGE1.json')
    assert prior['status'] == 'PASS'
    frozen, freeze_commit = pushed_protocol()
    assert prior['freeze_commit'] == freeze_commit
    path = WORK / 'MAIN_ROWS.jsonl'
    rows = generate('main', frozen, path)
    verify(prior['scores'])
    pilot_rows = read_rows(ROOT / prior['scores']['path'])
    for field in ('key_seed', 'text_seed', 'text_sha256'):
        assert {row[field] for row in pilot_rows}.isdisjoint(row[field] for row in rows)
    for form in FORMS:
        assert {row[form]['ciphertext_sha256'] for row in pilot_rows}.isdisjoint(
            row[form]['ciphertext_sha256'] for row in rows)
    cells = analyze(rows, frozen['eye'])
    verdicts = {}
    for law, layout in product(LAWS, LAYOUTS):
        verdicts[f'{law}/{layout}'] = {
            form: {feature: [lang for lang in LANGUAGES
                             if not cells[f'{law}/{layout}/{lang}'][form][feature]['compatible']]
                   for feature in FEATURES} for form in FORMS}
    record('STAGE2', status='COMPLETE', trials=len(rows), eye=frozen['eye'], cells=cells,
           scores=pin(path), roundtrip_characters=len(rows)*len(FORMS)*1027,
           incompatible_languages=verdicts, pilot_disjoint=True)


def audit():
    frozen, _ = pushed_protocol()
    checks = {}
    for fold, stage in (('pilot', 'STAGE1'), ('main', 'STAGE2')):
        receipt = read(OUT / f'{stage}.json')
        verify(receipt['scores'])
        rows = read_rows(ROOT / receipt['scores']['path'])
        assert analyze(rows, frozen['eye']) == receipt['cells']
        # Replay the first and last draws of each source book in every cell.
        ordinals = (0, 1, COUNT[fold]-2, COUNT[fold]-1)
        books, bodies, _ = selected_books()
        practice = Practice(read(FRAME)['framing'], bodies)
        checked = 0
        for row in rows:
            if row['ordinal'] not in ordinals:
                continue
            tick()
            label = f'{fold}/{row["language"]}/{row["ordinal"]}'
            book = books[f'{row["language"]}{row["ordinal"] % 2}']
            text, offsets = practice.source(book, seed(f'{label}/text'))
            assert row['offsets'] == offsets and rows_digest(text) == row['text_sha256']
            new = draw(practice, text, label, row['law'], row['layout'], controls=True)
            assert all(row[field] == value for field, value in new.items())
            checked += 1
        checks[fold] = dict(trial_count=len(rows), independent_domain_and_row_checks=checked)
    record('AUDIT', status='PASS', checks=checks, eye_reads=0)


if __name__ == '__main__':
    os.chdir(ROOT)
    sys.dont_write_bytecode = True
    command = sys.argv[1]
    if command in ('stage0', 'freeze', 'pilot', 'main', 'audit'):
        globals()[command]()
    else:
        raise SystemExit(f'Unknown stage {command}')
