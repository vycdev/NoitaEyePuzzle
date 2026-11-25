"""Run the one-worker PAIRGAP puzzle calibration and gated Eye measurement."""

import csv
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
from resource import RUSAGE_CHILDREN, getrusage
from shutil import rmtree
import subprocess
import sys
from time import process_time
from urllib.request import urlopen

from cz1759_model import prefix_lengths, signature_hits
from el1774_model import Practice
from el1774_run import rows_digest, tag_title
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from nj1775_model import bank, practice_draw
from nj1775_run import parse_body
from pg1781_stats import (CELLS, DRAWS, FEATURES, GAPS, LANGUAGES, REQUIRED, audit_counts, calibrate,
                          cell_scores, classify, mask_frame, pair_positions, permuted_exterior,
                          placement, recurrence, repeat_types)


OUT = ROOT / 'results/pairgap_1781_20261125'
WORK = ROOT / 'generated/pairgap_1781'
FRAME = 'results/commtrim_1761_20261125/PROTOCOL.json'
WINDOW_REPLAY = 'results/commtrim_1761_20261125/STAGE3.json'
EYE_PROTOCOL = 'results/resetname_1770_20261125/PROTOCOL.json'
EYE_PATH = 'data/derived/messages.json'
LEDGERS = ('notes/IDEAS.md', 'data/research-map.json', 'research-map.html', 'notes/EYE_FACTS.md')
SOURCE_PRIORS = (
    'results/eyelike_1774_20261125/PROTOCOL.json',
    'results/noadj_1775_20261125/PROTOCOL.json',
    'results/layoutread_1776_20261125/PROTOCOL.json',
    'results/hiddenw4_1772_20261125/OPEN_BOOKS.json',
    'results/hiddenw4_1772_20261125/SEALED_PROTOCOL.json',
    'results/jointlayout_1778_20261125/PILOT_PROTOCOL.json',
    'results/jointlayout_1778_20261125/DRAWS.json',
)
BOOKS = {
    'calibration': {'en': ((120, 'Treasure Island'), (550, 'Silas Marner')),
                    'fi': ((11879, 'Vaaralla'), (13023, 'Pieni elämäntarina'))},
    'holdout': {'en': ((421, 'Kidnapped'), (155, 'The Moonstone')),
                'fi': ((13733, 'Elsa'), (44207, 'Juho Vesainen'))},
}
ATTEMPTS = 500


@cache
def run_start():
    return read(OUT / 'START.json')


def clock(deadline):
    if awake() >= deadline:
        raise TimeoutError('Reached PAIRGAP awake budget')


def git(deadline, *args):
    clock(deadline)
    free_disk()
    return subprocess.check_output(['git', '-c', 'pack.threads=1', *args], cwd=ROOT,
                                   timeout=min(45, deadline - awake()))


def committed(path, deadline):
    return git(deadline, 'show', f'{run_start()["baseline_commit"]}:{path}')


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def checkpoint(name, status, **fields):
    path = OUT / f'{name}.json'
    if path.exists():
        raise FileExistsError(path)
    access = dict(utc=utc(), awake_seconds=round(awake() - run_start()['start_awake'], 3),
                  free_bytes=free_disk())
    write(path, dict(status=status, **access, **fields))
    print(name, status, access['awake_seconds'], flush=True)


def begin(stage, seconds):
    start = run_start()['start_awake']
    duration = run_start()['hard_awake_seconds']
    cap = start + seconds if stage == 'STAGE0' else awake() + seconds
    deadline = min(start + duration, cap)
    existing = read(OUT / f'{stage}_START.json')
    if existing is not None and stage in ('STAGE0', 'STAGE3'):
        assert not (OUT / f'{stage}.json').exists()
        deadline = existing['deadline_awake']
    clock(deadline)
    if existing is None:
        checkpoint(f'{stage}_START', 'RUNNING', deadline_awake=deadline)
    return deadline


def seed(label):
    return int.from_bytes(sha256(f'PAIRGAP_1781/{label}'.encode()).digest()[:8], 'big')


def prior_identities(values):
    if isinstance(values, list):
        for value in values:
            yield from prior_identities(value)
    elif isinstance(values, dict):
        for key, value in values.items():
            if key in {'id', 'book', 'title', 'normalized_sha256', 'sha256'} and isinstance(value, (int, str)):
                yield tag_title(value) if key == 'title' else str(value).split(':')[-1]
            else:
                yield from prior_identities(value)


def fetch_book(number, title, lang, deadline, pinned=None):
    catalog = f'https://www.gutenberg.org/ebooks/{number}'
    mirror = f'{"/".join(str(number)[:-1])}/{number}/{number}-0.txt'
    url = f'https://mirrors.xmission.com/gutenberg/{mirror}'
    path = WORK / 'sources' / f'pg{number}.txt'
    if not path.exists():
        try:
            clock(deadline)
            with urlopen(url, timeout=min(20, deadline - awake())) as response:
                payload = response.read(4_000_001)
        except OSError:
            clock(deadline)
            with urlopen(f'https://gutenberg.pglaf.org/{mirror}', timeout=min(20, deadline - awake())) as response:
                payload = response.read(4_000_001)
        assert 1_000 < len(payload) <= 4_000_000
        path.write_bytes(payload)
    if pinned is not None:
        verify(pinned['raw'])
    raw = path.read_text(encoding='utf-8-sig')
    header, plain = parse_body(raw)
    assert (tag_title(title) in tag_title(raw[:4096]) or f'EBOOK {number} ***' in raw[:800])
    assert len(plain) >= 25_000, f'Book {number} has only {len(plain)} normalized characters'
    declared = re.search(r'^Language:\s*(\w+)', header, re.I | re.M)
    if declared:
        assert declared[1].lower() == {'en': 'english', 'fi': 'finnish'}[lang]
    spec = dict(id=number, title=title, catalog=catalog, url=url, raw=pin(path),
                normalized_chars=len(plain), normalized_sha256=sha256(plain.encode()).hexdigest())
    if pinned is not None:
        assert spec == pinned
    return spec, plain


def corpus(deadline, pinned=None):
    books, bodies = {}, {}
    for fold, lang in product(BOOKS, LANGUAGES):
        key = f'{fold}/{lang}'
        books[key] = []
        for i, (number, title) in enumerate(BOOKS[fold][lang]):
            source, body = fetch_book(number, title, lang, deadline, None if pinned is None else pinned[key][i])
            books[key].append(source)
            bodies[number] = body
    return books, bodies


def read_eye(spec, deadline):
    raw = committed(EYE_PATH, deadline)
    assert spec['path'] == EYE_PATH and sha256(raw).hexdigest() == spec['sha256']
    messages = json.loads(raw)['messages']
    cipher = [messages[name]['values'][1:] for name in spec['names']]
    framed = (json.dumps(dict(ciphertext=cipher), sort_keys=True, indent=2) + '\n').encode()
    assert sha256(framed).hexdigest() == spec['framed_sha256']
    return cipher


def stage0():
    base_cpu = cpu()
    deadline = begin('STAGE0', 1500)
    terms = r'gapped.{0,15}pair|(?:bigram|digram).{0,15}recurr|skip[ -]?gram|pairgap|ordered glyph pair|lagged pair'
    ledger = {}
    for path in LEDGERS:
        text = committed(path, deadline).decode()
        ledger[path] = sorted({hit[0].lower() for hit in re.finditer(terms, text, re.I)})
    assert not any(ledger.values()), 'Review ledger matches before running the planned comparison'
    frame = json.loads(committed(FRAME, deadline))['framing']
    prior_windows = json.loads(committed(WINDOW_REPLAY, deadline))['maximal']
    eye_spec = json.loads(committed(EYE_PROTOCOL, deadline))['eye']
    openings, masked = mask_frame(frame)
    positions = pair_positions(frame['lengths'], masked)
    books, bodies = corpus(deadline)
    prior = set()
    for path in SOURCE_PRIORS:
        prior.update(prior_identities(json.loads(committed(path, deadline))))
    for spec in (spec for group in books.values() for spec in group):
        assert {str(spec['id']), tag_title(spec['title']), spec['normalized_sha256'],
                spec['raw']['sha256']}.isdisjoint(prior)
    assert len({spec['normalized_sha256'] for group in books.values() for spec in group}) == len(bodies)
    practice = Practice(frame, bodies)
    plain, _ = practice.source(books['calibration/en'][0], seed('control/text'))
    checks = {}
    for law in ('L1249', 'W4', 'C0nd'):
        clock(deadline)
        sites = bank('no-adjacent', seed(f'control/{law}/bank'))
        stats, encrypted = practice_draw(practice, plain, law, sites, seed(f'control/{law}/key'), audit=True)
        checks[law] = dict(messages=len(encrypted), cells=sum(map(len, encrypted)), doubles=stats['doubles'])
    cipher = read_eye(eye_spec, deadline)
    hits = signature_hits(cipher)
    assert sorted(map(tuple, frame['planted_windows'])) == hits == sorted(map(tuple, prior_windows))
    assert len(hits) == 18 and list(map(len, cipher)) == frame['lengths']
    assert prefix_lengths(cipher) == list(map(tuple, frame['opening_pairs']))
    del cipher
    checkpoint('STAGE0', 'PASS', base=run_start()['baseline_commit'], ledger_terms=terms, ledger_hits=ledger,
               related_prior=['LAG4_AND_ISOMORPH_PRECISION_20261024', 'ORACLEWIDTH2_1766', 'NOADJ1775'],
               previous_exact_test_found=False, framing_source=FRAME, copy_window_receipt=WINDOW_REPLAY,
               replayed_windows=len(hits), opening_lengths=openings, masked_positions=list(map(len, masked)),
               eligible_pair_positions_by_gap=list(map(len, positions)), eye_access='Framing replay only',
               eye_loads_including_initial_digest_retry=2,
               eye_pair_measurements=0, source_prior_paths=SOURCE_PRIORS, roundtrips=checks,
               cpu_seconds=round(cpu() - base_cpu, 6))
    dependencies = [pin(path) for path in sorted({Path(module.__file__).resolve()
                    for module in tuple(sys.modules.values()) if getattr(module, '__file__', None)
                    and Path(module.__file__).resolve().parent == ROOT / 'scripts'})]
    dependencies.append(pin(ROOT / 'scripts/eg1279_generator.py'))
    checkpoint('PROTOCOL', 'SPECIFIED_BEFORE_PILOT', frame=frame, eye=eye_spec, books=books,
               dependencies=dependencies, draws_per_law_language_fold=DRAWS, required_per_cell=REQUIRED,
               statistic='Count distinct repeated ordered glyph pairs by gap 1–12, pooled over all nine '
                         'bodies; sum the 12 counts for pooled. Endpoints must be in one body and outside '
                         'its longest shared opening and both sides of all full copy windows. Gaps remain '
                         'in original coordinates and can cross a masked interior. Within- and across-body '
                         'recurrences both count. Either endpoint in a window disqualifies an occurrence.',
               draws='Alternate two disjoint books per language per fold. Draw full independent '
                     'proposals with nj1775 non-adjacent banks and raw moves. Accept the first naturally '
                     'zero-double ciphertext per book slot. Rejected proposals resample source, bank and '
                     'key. No moves or ciphertexts are repaired.',
               null='One paired null per accepted deck. Independently relabel each message exterior '
                    'by a uniform 83-glyph bijection conditioned on keeping adjacent mask boundary '
                    'glyphs unequal. Keep all masked positions fixed.',
               selection='Use calibration only. Maximize the weakest of six per-cell scores then '
                         'total correct, using one common integer cutoff and one direction. Ties prefer '
                         'pooled then lower gaps, then higher-is-small, then lower cutoff.',
               decision='Pass only if the selected rule gets at least 32/40 in each of the six '
                        'holdout cells. Holdout eyes reference uses these same six distributions and '
                        'the pooled paired-null holdout. Eye percentiles use midranks; inside both '
                        'means inside some small and some free central 90% midrank bands. Otherwise '
                        'choose whichever family has a percentile closest to 50, using cutoff side '
                        'to break ties. Freeze and push the selected rule and holdouts before Eye scoring.',
               seed_rule='SHA256 PAIRGAP_1781/<fold>/<lang>/<ordinal>/<law>/<attempt>/<text|bank|key>, '
                         'first 8 bytes big-endian; null seeds use null/<message> in place of text.',
               proposal_cap_per_deck=ATTEMPTS)


def pilot_inputs(deadline):
    protocol = read(OUT / 'PROTOCOL.json')
    for spec in protocol['dependencies']:
        verify(spec)
    _, bodies = corpus(deadline, protocol['books'])
    frame = protocol['frame']
    _, masked = mask_frame(frame)
    return Practice(frame, bodies), protocol['books'], masked, pair_positions(frame['lengths'], masked)


def proposals(practice, book, law, label, deadline):
    for attempt in range(1, ATTEMPTS + 1):
        clock(deadline)
        draw = f'{label}/{attempt}'
        text, _ = practice.source(book, seed(f'{draw}/text'))
        readers = bank('no-adjacent', seed(f'{draw}/bank'))
        key_seed = seed(f'{draw}/key')
        stats, cipher = practice_draw(practice, text, law, readers, key_seed)
        if stats['doubles'] == 0:
            return attempt, text, readers, key_seed, cipher
    raise RuntimeError(f'No natural zero in {ATTEMPTS} attempts at {label}')


def generate(path, fold, practice, books, masked, positions, deadline, seen):
    columns = ('law', 'language', 'ordinal', 'book', 'attempts', *FEATURES,
               *(f'null_{feature}' for feature in FEATURES))
    cells = {cell: [] for cell in CELLS}
    with path.open('x', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator='\n')
        writer.writeheader()
        for law, lang in CELLS:
            for ordinal in range(DRAWS):
                label = f'{fold}/{lang}/{ordinal}/{law}'
                book = books[f'{fold}/{lang}'][ordinal % 2]
                attempt, text, readers, key_seed, cipher = proposals(practice, book, law, label, deadline)
                for kind, rows in (('cipher', cipher), ('text', text)):
                    digest = rows_digest(rows)
                    assert digest not in seen[kind]
                    seen[kind].add(digest)
                if ordinal in (0, 1, DRAWS - 2, DRAWS - 1):
                    _, replay = practice_draw(practice, text, law, readers, key_seed, audit=True)
                    assert replay == cipher
                null = permuted_exterior(cipher, masked, [seed(f'{label}/{attempt}/null/{i}')
                                                          for i in range(len(cipher))], lambda: clock(deadline))
                scores = recurrence(cipher, positions)
                null_scores = recurrence(null, positions)
                audit_counts(cipher, masked, scores)
                audit_counts(null, masked, null_scores)
                row = dict(law=law, language=lang, ordinal=ordinal, book=book['id'], attempts=attempt,
                           **scores, **{f'null_{key}': value for key, value in null_scores.items()})
                writer.writerow(row)
                cells[law, lang].append(row)
    return cells


def reference_scores(data, rule):
    feature = rule['feature']
    return {cell: [row[feature] for row in data[cell]] for cell in CELLS}


def pilot():
    base_cpu = cpu()
    deadline = begin('STAGE1', 3600)
    args = pilot_inputs(deadline)
    seen = {'cipher': set(), 'text': set()}
    cal_path = OUT / 'CALIBRATION.csv'
    hold_path = OUT / 'HOLDOUT.csv'
    calibration = generate(cal_path, 'calibration', *args, deadline, seen)
    rule, best_by_feature = calibrate(calibration)
    checkpoint('CALIBRATION', 'SELECTED', rule=rule, best_by_feature=best_by_feature, scores=pin(cal_path))
    holdout = generate(hold_path, 'holdout', *args, deadline, seen)
    counts = cell_scores(reference_scores(holdout, rule), rule)
    status = 'PASS' if min(counts.values()) >= REQUIRED else 'POWER_STOP'
    ranges = {}
    for scope, partition in (('calibration', calibration), ('holdout', holdout)):
        feature = rule['feature']
        ranges[scope] = {f'{law}/{lang}': dict(
            attempts=sum(row['attempts'] for row in values),
            score_range=[min(row[feature] for row in values), max(row[feature] for row in values)],
            null_range=[min(row[f'null_{feature}'] for row in values), max(row[f'null_{feature}'] for row in values)],
            null_called_small=sum(classify(row[f'null_{feature}'], rule) for row in values))
            for (law, lang), values in partition.items()}
    checkpoint('STAGE1', status, holdout_correct=counts, per_cell=DRAWS, required=REQUIRED,
               rule=rule, ranges=ranges, holdout=pin(hold_path), calibration=pin(cal_path),
               accepted_decks=len(seen['cipher']), roundtrip_cells=len(seen['cipher']) * 1027,
               extra_physical_replays=48, independent_count_checks=2 * len(seen['cipher']),
               cpu_seconds=round(cpu() - base_cpu, 6))


def freeze():
    deadline = begin('STAGE2', 300)
    power = read(OUT / 'STAGE1.json')
    if power['status'] != 'PASS':
        checkpoint('STAGE2', 'SKIPPED_BY_POWER_GATE')
        return
    for name in ('holdout', 'calibration'):
        clock(deadline)
        verify(power[name])
    checkpoint('FREEZE', 'READY_TO_PUSH', protocol=pin(OUT / 'PROTOCOL.json'),
               pilot=pin(OUT / 'STAGE1.json'), holdout=power['holdout'], rule=power['rule'])


def measure_eye():
    base_cpu = cpu()
    assert not (OUT / 'EYE_ACCESS.json').exists(), 'The sole Eye measurement has already started'
    deadline = begin('STAGE3', 300)
    if read(OUT / 'STAGE1.json')['status'] != 'PASS':
        checkpoint('STAGE3', 'SKIPPED_BY_POWER_GATE', eye_pair_measurements=0)
        return
    path = OUT / 'FREEZE.json'
    relative = path.relative_to(ROOT)
    git(deadline, 'fetch', '--no-auto-gc', 'origin', 'main')
    commit = git(deadline, 'log', '-1', '--format=%H', 'origin/main', '--', str(relative)).decode().strip()
    remote = git(deadline, 'rev-parse', 'origin/main').decode().strip()
    assert git(deadline, 'show', f'{remote}:{relative}') == path.read_bytes()
    frozen = read(path)
    for part in ('protocol', 'pilot', 'holdout'):
        verify(frozen[part])
    protocol = read(ROOT / frozen['protocol']['path'])
    for spec in protocol['dependencies']:
        verify(spec)
    with (ROOT / frozen['holdout']['path']).open(newline='') as stream:
        holdout = list(csv.DictReader(stream))
    rule = frozen['rule']
    feature = rule['feature']
    reference = {f'{law}/{lang}': [int(row[feature]) for row in holdout
                                  if row['law'] == law and row['language'] == lang] for law, lang in CELLS}
    reference['null'] = [int(row[f'null_{feature}']) for row in holdout]
    assert len(reference['null']) == 240
    _, masked = mask_frame(protocol['frame'])
    positions = pair_positions(protocol['frame']['lengths'], masked)
    pushed = read(OUT / 'STAGE2.json')
    if pushed is None:
        checkpoint('STAGE2', 'PUSH_VERIFIED', freeze_commit=commit, remote_main=remote)
    else:
        assert pushed['freeze_commit'] == commit
    checkpoint('EYE_ACCESS', 'AUTHORIZED', freeze_commit=commit, planned_eye_reads=1)
    cipher = read_eye(protocol['eye'], deadline)
    if feature == 'pooled':
        value = sum(repeat_types(cipher, eligible) for eligible in positions)
    else:
        value = repeat_types(cipher, positions[GAPS.index(int(feature.removeprefix('gap_')))])
    percentiles = {key: placement(values, value) for key, values in reference.items()}
    small = [result for key, result in percentiles.items() if key.startswith(('L1249/', 'W4/'))]
    free = [result for key, result in percentiles.items() if key.startswith('C0nd/')]
    if all(any(row['inside_central_90_percent'] for row in group) for group in (small, free)):
        verdict = 'inside both'
    else:
        small_distance, free_distance = (min(abs(row['percentile'] - 50) for row in group)
                                         for group in (small, free))
        closer_small = classify(value, rule) if small_distance == free_distance else small_distance < free_distance
        verdict = 'closer to small moves' if closer_small else 'closer to free moves'
    checkpoint('STAGE3', 'COMPLETE', eye_pair_measurements=1, rule=rule, value=value,
               percentiles=percentiles, verdict=verdict, cpu_seconds=round(cpu() - base_cpu, 6))


def cleanup():
    base_cpu = cpu()
    clock(run_start()['start_awake'] + run_start()['hard_awake_seconds'])
    generated = [pin(path) for path in sorted(WORK.glob('sources/pg*.txt'))]
    bytes_before = sum(path.stat().st_size for path in WORK.rglob('*') if path.is_file())
    rmtree(WORK)
    stages = {name: read(OUT / f'{name}.json') for name in ('STAGE0', 'STAGE1', 'STAGE2', 'STAGE3')}
    total = sum(receipt.get('cpu_seconds', 0) for receipt in stages.values()) + cpu() - base_cpu
    checkpoint('CLOSEOUT', 'COMPLETE', generated_bytes_before_cleanup=bytes_before, public_downloads=generated,
               retained_ignored_paths=[], engine_cpu_seconds=round(total, 6), workers=1,
               helper_workers_started=0, readable_eye_text=False, recovery_gate_credit=0)


def reproduce():
    deadline = awake() + 3600
    args = pilot_inputs(deadline)
    seen = {'cipher': set(), 'text': set()}
    metrics = {}
    for fold in BOOKS:
        path = WORK / 'tmp' / f'{fold}.csv'
        metrics[fold] = generate(path, fold, *args, deadline, seen)
        verify(pin(OUT / f'{fold.upper()}.csv'), path)
        path.unlink()
    rule, _ = calibrate(metrics['calibration'])
    power = read(OUT / 'STAGE1.json')
    assert rule == power['rule'] and cell_scores(reference_scores(metrics['holdout'], rule), rule) == power['holdout_correct']
    rmtree(WORK)
    print('Both synthetic score tables and the power decision replayed exactly.')


if __name__ == '__main__':
    commands = {'stage0': stage0, 'pilot': pilot, 'freeze': freeze, 'eye': measure_eye,
                'cleanup': cleanup, 'reproduce': reproduce}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        raise SystemExit(f'Expected one of {", ".join(commands)}')
    (WORK / 'sources').mkdir(parents=True, exist_ok=True)
    (WORK / '.gitignore').touch()
    (WORK / '.gitignore').write_text('*\n')
    environment(WORK / 'tmp')
    commands[sys.argv[1]]()
