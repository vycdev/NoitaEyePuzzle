"""Freeze, run and replay the one-worker NOADJ puzzle calibration."""

import csv
from functools import cache
from hashlib import sha256
from itertools import product
import json
from math import floor, isclose
from pathlib import Path
import re
from shutil import disk_usage, rmtree
from statistics import median, quantiles
import subprocess
import sys
from time import process_time
from urllib.request import urlopen

from cz1759_sources import normalize
from el1774_model import Practice, measure
from el1774_run import (FRAME, OLD_READERS, OLD_RESET, EYE_VALUES, git, quantile, rows_digest,
                         seed as old_seed, tag_title)
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from nj1775_model import CELLS, FEATURES, LANGUAGES, LAWS, LAYOUTS, bank, layout_sizes, practice_draw, verify_small_banks

OUT = ROOT / 'results/noadj_1775_20261125'
WORK = ROOT / 'generated/noadj_1775'
OLD = ROOT / 'results/eyelike_1774_20261125'
OLD_WORK = ROOT / 'generated/eyelike_1774'
BOOKS = {
    'en0': (79525, 'The flapper wife', 'Beatrice Burton'),
    'en1': (79731, 'On the edge of a moor', 'Amy Le Feuvre'),
    'fi0': (79898, 'Jumalten ja ihmisten suosikit', 'Elsa Soini'),
    'fi1': (79956, 'Setä Samulin ylioppilaana', 'Margit Borg'),
}
PILOT_COUNT = 40
MAIN_MIN = 150
MAIN_MAX = 300
MAIN_SECONDS = 4200
CLOSEOUT_SECONDS = 300


@cache
def start():
    return read(OUT / 'START.json')


def tick():
    elapsed = awake() - start()['start_awake']
    if not 0 <= elapsed < start()['hard_awake_seconds']:
        raise TimeoutError(f'NOADJ hard limit at {elapsed:.3f} awake seconds')
    return elapsed


def checkpoint(name, status, **fields):
    path = OUT / f'{name}.json'
    if path.exists():
        raise FileExistsError(path)
    row = dict(status=status, utc=utc(), awake_seconds=round(tick(), 3),
               free_bytes=disk_usage(ROOT).free, **fields)
    write(path, row)
    print(f'{name} {status} at {row["awake_seconds"]:.3f} awake seconds', flush=True)


def seed(label):
    return int.from_bytes(sha256(f'NOADJ_1775/{label}'.encode()).digest()[:8], 'big')


def body(spec):
    verify(spec['raw'])
    raw = (ROOT / spec['raw']['path']).read_text(encoding='utf-8-sig')
    return parse_body(raw)[1]


def parse_body(raw):
    header, plain, _ = re.split(r'^\*\*\*[^\S\n]*(?:START|END) OF [^\n]+\*\*\*[^\S\n]*$',
                                raw, maxsplit=2, flags=re.M)
    return header, normalize(plain)


def mirror(book):
    digits = '/'.join(str(book)[:-1])
    return f'https://mirrors.xmission.com/gutenberg/{digits}/{book}/{book}-0.txt'


def restore_source(path, url):
    if path.exists():
        return
    with urlopen(url, timeout=25) as response:
        payload = response.read(4_000_001)
    assert 1_000 < len(payload) <= 4_000_000
    path.write_bytes(payload)


def book_identity(spec):
    return (int(str(spec['id']).split(':')[-1]), tag_title(spec['title']), spec['raw']['sha256'],
            spec.get('space_fold_sha256', spec['normalized_sha256']))


def select_books():
    reserved = [*read(OLD_RESET / 'PROTOCOL.json')['books'].values(),
                *(b for fold in read(OLD_READERS / 'PROTOCOL.json')['books'].values() for b in fold.values()),
                *read(OLD / 'PROTOCOL.json')['books'].values()]
    excluded = {book_identity(spec) for spec in reserved}
    selected = {}
    for label, (number, title, author) in BOOKS.items():
        tick()
        lang = label[:2]
        path = WORK / 'sources' / f'pg{number}.txt'
        url = mirror(number)
        restore_source(path, url)
        raw = path.read_text(encoding='utf-8-sig')
        header, plain = parse_body(raw)
        assert len(plain) >= 25000
        language = re.search(r'^Language:\s*(\w+)', header, re.I | re.M)
        if language:
            assert language[1].lower() == {'en': 'english', 'fi': 'finnish'}[lang]
        else:
            assert f'EBOOK {number} ***' in raw[:800]
        spec = dict(id=number, title=title, author=author, language=lang, fetch_url=url,
                    catalog=f'https://www.gutenberg.org/ebooks/{number}', raw=pin(path),
                    normalized_chars=len(plain), normalized_sha256=sha256(plain.encode()).hexdigest())
        assert all(all(a != b for a, b in zip(book_identity(spec), other, strict=True))
                   for other in excluded)
        selected[label] = spec
        excluded.add(book_identity(spec))
    return selected, sorted({book_identity(spec)[0] for spec in reserved})


def setup_practice(books, allow_restore=False):
    bodies = {}
    for spec in books.values():
        if allow_restore:
            restore_source(ROOT / spec['raw']['path'], spec['fetch_url'])
        plain = body(spec)
        assert (len(plain), sha256(plain.encode()).hexdigest()) == (
            spec['normalized_chars'], spec['normalized_sha256'])
        bodies[spec['id']] = plain
    return Practice(read(FRAME)['framing'], bodies)


def stage0():
    baseline = start()['baseline_commit']
    eye_spec = read(OLD_RESET / 'PROTOCOL.json')['eye']
    eye_path = eye_spec['path']
    ledger = {
        'notes/IDEAS.md': '735/740 independent banks used within-bank moves and delays for different statistics. '
                          '1323 compares fixed strides on returns. 905 counts early bank membership.',
        'data/research-map.json': '905 and 1323 repeat the related results. 1774 compares separate marginals.',
        'research-map.html': 'Rendered map confirms those related entries.',
        'notes/EYE_FACTS.md': 'Facts 2/66/77/79 provide the three targets, with no natural joint independent-bank test.',
        'related_notes': ['GAP_PARITY_SIGNATURE_20261030.md', 'SPARSE_READER_DOSE_20261030.md',
                          'RING_ASSIGNMENT_SOLVER_20261027.md', 'READERSTEP_20261111.md'],
    }
    checkpoint('STAGE0_START', 'RUNNING', previous_exact_test_found=False, ledger_commit=baseline,
               ledger_review=ledger, eye_input=eye_path,
               eye_scope='One read to replay the three fact 79 statistics, with no new Eye prediction.')
    assert eye_path == 'data/derived/messages.json'
    observed = json.loads(git('show', f'{baseline}:{eye_path}'))['messages']
    cipher = [observed[name]['values'][1:] for name in eye_spec['names']]
    replay, _ = measure(cipher, check_domains=True)
    pairs = sum(len(line) - 1 for line in cipher)
    if replay != EYE_VALUES or pairs != 1018:
        checkpoint('STAGE0', 'REPLAY_MISMATCH', eye=replay, adjacent_pairs=pairs)
        return
    del observed, cipher

    old_books = read(OLD / 'PROTOCOL.json')['books']
    practice = setup_practice(old_books)
    archive = { (row['language'], row['ordinal']): row for row in read_rows(OLD_WORK / 'PILOT_ROWS.jsonl')
                if row['law'] == 'L1249' and row['layout'] == 'floor' }
    controls = {}
    for lang, i in product(LANGUAGES, range(2)):
        old = archive[lang, i]
        text, offsets = practice.source(old_books[f'{lang}{i}'], old_seed(f'pilot/{lang}/{i}/text'))
        assert offsets == old['offsets'] and rows_digest(text) == old['text_sha256']
        controls[lang, i] = text
    pure = {name: [] for name in ('random', 'no-adjacent')}
    for layout, results in pure.items():
        for ordinal in range(50):
            tick()
            lang = LANGUAGES[ordinal % 2]
            text = controls[lang, ordinal // 2 % 2]
            label = f'pure/{layout}/{ordinal}'
            readers = bank(layout, seed(f'{label}/bank'))
            stats, cipher = practice_draw(practice, text, 'identity', readers, seed(f'{label}/key'))
            assert len({g for line in cipher for g in line}) <= 83
            results.append(stats['doubles'])
    if any(pure['no-adjacent']) or sum(x > 0 for x in pure['random']) <= 25:
        checkpoint('STAGE0', 'STRUCTURAL_FAIL', pure_double_counts=pure, eye=replay)
        return
    sizes = layout_sizes()
    assert sizes['no-adjacent']['subsets'] == 10_945_539_997_639_940
    toy_checks = verify_small_banks()
    roundtrips = []
    for (law, layout, lang), i in product(CELLS, range(2)):
        tick()
        label = f'control/{lang}/{i}/{law}/{layout}'
        sites = bank(layout, seed(f'{label}/bank'))
        stats, cipher = practice_draw(practice, controls[lang, i], law, sites, seed(f'{label}/key'), audit=True)
        roundtrips.append(dict(label=label, ciphertext_sha256=rows_digest(cipher), **stats))
    checkpoint('STAGE0', 'PASS', eye=replay, eye_reads=1, adjacent_pairs=pairs,
               replay_flatness_equal=True, pure_double_counts=pure, archived_control_texts=len(controls),
               pure_positive_counts={layout: sum(x > 0 for x in values) for layout, values in pure.items()},
               layout_sizes=sizes, exhaustive_tiny_sampler_cells=toy_checks,
               controls=roundtrips, known_key_roundtrip_characters=(len(roundtrips) + 100) * 1027,
               fresh_pilot_or_main_draws=0)


def freeze():
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    checkpoint('STAGE1_START', 'RUNNING', workers=1)
    books, excluded = select_books()
    dependencies = {FRAME, OLD / 'PROTOCOL.json', OLD_RESET / 'PROTOCOL.json',
                    OLD_READERS / 'PROTOCOL.json', OUT / 'STAGE0.json', OUT / 'START.json',
                    ROOT / 'scripts/eg1279_generator.py', Path(__file__).resolve()}
    for module in tuple(sys.modules.values()):
        path = getattr(module, '__file__', None)
        if path:
            path = Path(path).resolve()
            if path.suffix == '.py' and path.parent == ROOT / 'scripts':
                dependencies.add(path)
    checkpoint(
        'PROTOCOL', 'FROZEN', dependencies=[pin(path) for path in sorted(dependencies)],
        workers=1, python=sys.version.split()[0], books=books, excluded_book_ids=excluded,
        laws=LAWS, layouts=LAYOUTS, languages=LANGUAGES, eye=EYE_VALUES,
        cards=83, reader_sites=27, bodies=read(FRAME)['framing']['lengths'],
        source='1774 source scaffold and normalization. Alternate two books per language. The same prose is '
               'used across laws and layouts for a language and ordinal. Distinct phase seeds.',
        layout_sampling='Floor fixed 0,3,...,78. Random is the first ordered sample of 27 from range(83), '
                        'matching 1774 raw. No-adjacent samples one uniform marked site, one uniform weak '
                        'composition of 29 extra spaces among 27 gaps, and one uniform reader naming. '
                        'Each bank is shared across move laws at the same ordinal.',
        move_sampling='1774 raw: L1249 uniform even defect 0 or 2. W4 and W8 uniform derangements on '
                      'uniform exact-width supports. Those three pin letter zero to identity. Free C0nd '
                      'draws all 27 rows as independent uniform permutations. Neither banks nor moves '
                      'are rejected or repaired for observed doubles.',
        seed_rule='First big-endian uint64 of SHA256(NOADJ_1775/<label>). Source label '
                  '<pilot|main>/<language>/<ordinal>/text. Replace /text with /<layout>/bank '
                  'or /<law>/<layout>/key for the other seeds.',
        measurements='Replay fact 79: within-body adjacent doubles including shared openings, normalized '
                     'Simpson flatness over the 83-symbol alphabet, and empty strict reset domains after '
                     '18 positions with shared-prefix nodes deduplicated. Use the same fixed floor grid '
                     'to measure every packet, irrespective of the generating bank.',
        decision='Use only natural zero-double rows for the primary flatness and empties intervals. '
                 'Pass each language if at least 2% of all draws have zero doubles, at least 15 draws '
                 'have zero doubles, and both Eye targets fall in the inclusive central 98% intervals. '
                 'For all-draw comparison apply the 1774 marginal rule (2% zero and both all-draw '
                 'intervals, with no 15-zero minimum). A move/layout fails the bilingual rule only '
                 'when it fails in both languages. One pass is a single-language result.',
        quantiles='Linear interpolation at 1%, 50%, and 99%. Eye percentiles are empirical midranks.',
        pilot='40 per cell. Require floor L1249 to fail at least one of flatness or empties in both '
              'languages, and at least one common other move/layout to pass in both. '
              'Any power stop omits main; pilot points never enter main.',
        allocation='Estimate one-worker time per draw count from total pilot generation time. '
                   'Choose the largest whole count from 150 to 300 fitting available main time, '
                   'after a 25% timing reserve. Main time is at most 4200 awake seconds and leaves '
                   'at least 300 awake seconds for closeout.',
        pilot_count=PILOT_COUNT, main_count_range=[MAIN_MIN, MAIN_MAX], main_awake_seconds=MAIN_SECONDS,
        eye_reads_after_stage0=0, recovery_fit=False, hard_awake_seconds=start()['hard_awake_seconds'],
    )


def pushed_protocol():
    path = OUT / 'PROTOCOL.json'
    relative = path.relative_to(ROOT).as_posix()
    commit = git('log', '-1', '--format=%H', '--', relative).decode().strip()
    assert git('show', f'{commit}:{relative}') == path.read_bytes()
    subprocess.run(['git', 'merge-base', '--is-ancestor', commit, 'origin/main'],
                   cwd=ROOT, timeout=25, check=True)
    data = read(path)
    assert data['status'] == 'FROZEN' and data['python'] == sys.version.split()[0]
    for spec in data['dependencies']:
        verify(spec)
    return data, commit


def draw_row(practice, source, book, fold, lang, i, law, layout, audit=False):
    text, offsets = source
    label = f'{fold}/{lang}/{i}'
    bank_seed = seed(f'{label}/{layout}/bank')
    key_seed = seed(f'{label}/{law}/{layout}/key')
    readers = bank(layout, bank_seed)
    values, cipher = practice_draw(practice, text, law, readers, key_seed, audit=audit)
    return dict(language=lang, ordinal=i, book=book['id'], law=law, layout=layout, bank_seed=bank_seed,
                key_seed=key_seed, source_seed=seed(f'{label}/text'), offsets=offsets,
                text_sha256=rows_digest(text), ciphertext_sha256=rows_digest(cipher), **values)


def generate(protocol, fold, n, path, deadline):
    books = protocol['books']
    practice = setup_practice(books, allow_restore=True)
    texts, keys, ciphertexts = set(), set(), set()
    with path.open('x', encoding='utf-8') as stream:
        for lang, i in product(LANGUAGES, range(n)):
            if awake() >= deadline:
                raise TimeoutError(f'{fold} deadline after {len(ciphertexts)} draws')
            book = books[f'{lang}{i % 2}']
            source = practice.source(book, seed(f'{fold}/{lang}/{i}/text'))
            digest = rows_digest(source[0])
            assert digest not in texts
            texts.add(digest)
            for law, layout in product(LAWS, LAYOUTS):
                row = draw_row(practice, source, book, fold, lang, i, law, layout)
                assert row['key_seed'] not in keys and row['ciphertext_sha256'] not in ciphertexts
                keys.add(row['key_seed'])
                ciphertexts.add(row['ciphertext_sha256'])
                stream.write(json.dumps(row, sort_keys=True, separators=(',', ':')) + '\n')
    assert len(ciphertexts) == len(CELLS) * n


def read_rows(path):
    with path.open(encoding='utf-8') as stream:
        return [json.loads(line) for line in stream]


def summarize(values, eye):
    if not values:
        return dict(n=0, median=None, central98=None, eye=eye, eye_percentile=None, compatible=False)
    cuts = [quantile(values, p) for p in (1, 50, 99)]
    independent = quantiles(values, n=100, method='inclusive') if len(values) > 1 else values * 99
    assert all(isclose(actual, expected, abs_tol=1e-14)
               for actual, expected in zip(cuts, (independent[0], median(values), independent[-1]), strict=True))
    less, equal = sum(x < eye for x in values), values.count(eye)
    return dict(n=len(values), median=cuts[1], central98=[cuts[0], cuts[2]], eye=eye,
                eye_percentile=50 * (2 * less + equal) / len(values), below_eye=less, equal_eye=equal,
                compatible=cuts[0] <= eye <= cuts[2])


def analyze(rows, n, eye):
    cells = {}
    for law, layout, lang in CELLS:
        cell = [r for r in rows if (r['law'], r['layout'], r['language']) == (law, layout, lang)]
        assert sorted(r['ordinal'] for r in cell) == list(range(n))
        zero = [r for r in cell if r['doubles'] == 0]
        rate_ok = len(zero) * 50 >= n
        zero_ok = len(zero) >= 15
        views = {}
        for mode, subset in (('natural_zero', zero), ('all_draws', cell)):
            stats = {feat: summarize([r[feat] for r in subset], eye[feat]) for feat in FEATURES}
            misses = [feat for feat in FEATURES[1:] if not stats[feat]['compatible']]
            views[mode] = dict(stats=stats, interval_misses=misses,
                               passes=rate_ok and (mode == 'all_draws' or zero_ok) and not misses)
        cells[f'{law}/{layout}/{lang}'] = dict(
            draws=n, zero_draws=len(zero), natural_zero_rate=len(zero)/n,
            rate_pass=rate_ok, zero_sample_pass=zero_ok, **views)
    return cells


def pilot():
    protocol, commit = pushed_protocol()
    tick()
    opened = awake()
    cpu = process_time()
    path = WORK / 'PILOT_ROWS.jsonl'
    generate(protocol, 'pilot', PILOT_COUNT, path, start()['start_awake'] + start()['hard_awake_seconds'])
    duration = awake() - opened
    cells = analyze(read_rows(path), PILOT_COUNT, protocol['eye'])
    baseline_interval_misses = {
        lang: cells[f'L1249/floor/{lang}']['natural_zero']['interval_misses'] for lang in LANGUAGES
    }
    bilingual_alternatives = [
        f'{law}/{layout}' for law, layout in product(LAWS, LAYOUTS)
        if (law, layout) != ('L1249', 'floor')
        and all(cells[f'{law}/{layout}/{lang}']['natural_zero']['passes'] for lang in LANGUAGES)
    ]
    time_available = min(MAIN_SECONDS, start()['hard_awake_seconds'] - tick() - CLOSEOUT_SECONDS)
    per_count_seconds = 1.25 * duration / PILOT_COUNT
    main_count = min(MAIN_MAX, floor(time_available / per_count_seconds))
    if not all(baseline_interval_misses.values()) or not bilingual_alternatives:
        status = 'POWER_STOP'
    elif main_count < MAIN_MIN:
        status = 'TIME_STOP'
    else:
        status = 'PASS'
    checkpoint('STAGE1', status, freeze_commit=commit, rows=pin(path), cells=cells,
               pilot_generation_awake_seconds=duration, pilot_cpu_seconds=process_time() - cpu,
               baseline_interval_misses=baseline_interval_misses, bilingual_alternatives=bilingual_alternatives,
               available_main_awake_seconds=time_available, planned_main_awake_seconds=per_count_seconds * main_count,
               selected_main_draws_per_cell=main_count if status == 'PASS' else None)


def export_csv(cells):
    path = OUT / 'CELL_SCORES.csv'
    with path.open('x', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(('law', 'layout', 'language', 'draws', 'zero_draws', 'natural_zero_rate',
                         'view', 'joint_pass', 'feature', 'sample_size', 'median', 'central98_low',
                         'central98_high', 'eye_value', 'eye_percentile', 'interval_contains_eye'))
        for law, layout, lang in CELLS:
            cell = cells[f'{law}/{layout}/{lang}']
            for mode in ('natural_zero', 'all_draws'):
                result = cell[mode]
                for name, stat in result['stats'].items():
                    writer.writerow((law, layout, lang, cell['draws'], cell['zero_draws'],
                                     cell['natural_zero_rate'], mode, result['passes'],
                                     name, stat['n'], stat['median'], *(stat['central98'] or (None, None)),
                                     stat['eye'], stat['eye_percentile'], stat['compatible']))
    return path


def main():
    protocol, commit = pushed_protocol()
    pilot_result = read(OUT / 'STAGE1.json')
    assert pilot_result['status'] == 'PASS' and pilot_result['freeze_commit'] == commit
    verify(pilot_result['rows'])
    n = pilot_result['selected_main_draws_per_cell']
    checkpoint('STAGE2_START', 'RUNNING', draws_per_cell=n, freeze_commit=commit, workers=1)
    opened, cpu = awake(), process_time()
    deadline = min(opened + MAIN_SECONDS, start()['start_awake'] + start()['hard_awake_seconds'] - CLOSEOUT_SECONDS)
    path = WORK / 'MAIN_ROWS.jsonl'
    try:
        generate(protocol, 'main', n, path, deadline)
    except TimeoutError as error:
        checkpoint('STAGE2', 'TIME_STOP', rows=pin(path), reason=str(error))
        return
    rows = read_rows(path)
    pilot_rows = read_rows(ROOT / pilot_result['rows']['path'])
    for field in ('source_seed', 'key_seed', 'text_sha256', 'ciphertext_sha256'):
        assert {r[field] for r in rows}.isdisjoint(r[field] for r in pilot_rows)
    cells = analyze(rows, n, protocol['eye'])
    scores = export_csv(cells)
    checkpoint('STAGE2', 'COMPLETE', rows=pin(path), cell_scores=pin(scores),
               cells=cells, draws_per_cell=n, draws_total=len(rows), roundtrip_characters=len(rows)*1027,
               main_awake_seconds=awake() - opened, main_cpu_seconds=process_time() - cpu,
               disjoint_from_pilot=['source_seed', 'key_seed', 'text_sha256', 'ciphertext_sha256'])


def closeout():
    tick()
    protocol, commit = pushed_protocol()
    phases = [('pilot', read(OUT / 'STAGE1.json'), PILOT_COUNT)]
    full = read(OUT / 'STAGE2.json')
    if full and full['status'] == 'COMPLETE':
        phases.append(('main', full, full['draws_per_cell']))
        verify(full['cell_scores'])
    checkpoint('STAGE3_START', 'RUNNING', freeze_commit=commit)
    practice = setup_practice(protocol['books'])
    audits = {}
    for fold, receipt, n in phases:
        verify(receipt['rows'])
        rows = read_rows(ROOT / receipt['rows']['path'])
        assert analyze(rows, n, protocol['eye']) == receipt['cells']
        checked = 0
        for row in rows:
            lang, i = row['language'], row['ordinal']
            if i not in {0, 1, n - 2, n - 1}:
                continue
            tick()
            book = protocol['books'][f'{lang}{i % 2}']
            source = practice.source(book, seed(f'{fold}/{lang}/{i}/text'))
            assert row == draw_row(practice, source, book, fold, lang, i, row['law'], row['layout'], audit=True)
            checked += 1
        audits[fold] = dict(rows=len(rows), exact_independent_draw_replays=checked)
    retain = sum(path.stat().st_size for path in WORK.rglob('*') if path.is_file())
    drop = retain >= 1 << 30
    if drop:
        rmtree(WORK)
    checkpoint('STAGE3', 'COMPLETE', audits=audits, generated_bytes_before_cleanup=retain,
               generated_owned_dir_kept=not drop,
               kept_reason='Pinned public source copies and reproducible synthetic scores below 1 GiB' if not drop else None,
               eye_reads_after_stage0=0, return_count_statistics_used=False, recovery_gate_credit=0)


def reproduce(fold):
    protocol, _ = pushed_protocol()
    receipt = read(OUT / ('STAGE1.json' if fold == 'pilot' else 'STAGE2.json'))
    n = receipt['cells']['L1249/floor/en']['draws']
    path = WORK / 'tmp' / f'{fold}-reproduce.jsonl'
    generate(protocol, fold, n, path, awake() + MAIN_SECONDS)
    verify(receipt['rows'], path)
    path.unlink()
    print(f'{fold} score log is byte-identical')


if __name__ == '__main__':
    for part in ('sources', 'tmp', 'cache'):
        (WORK / part).mkdir(parents=True, exist_ok=True)
    ignore = WORK / '.gitignore'
    if not ignore.exists():
        ignore.write_text('*\n')
    environment(WORK / 'tmp')
    command = sys.argv[1]
    if command in ('stage0', 'freeze', 'pilot', 'main', 'closeout'):
        globals()[command]()
    elif command == 'reproduce' and sys.argv[2] in ('pilot', 'main'):
        reproduce(sys.argv[2])
    else:
        raise SystemExit('Expected stage0, freeze, pilot, main, closeout, or reproduce pilot|main')
