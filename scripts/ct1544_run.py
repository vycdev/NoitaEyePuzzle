"""Freeze and run the matched Noita copy-tie practice comparison."""
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace
import os
import shutil
import subprocess
import sys
import unicodedata

import ag1539_grade as grading
import ag1539_run as harness
from bg1535_run import case_from
from cr1413_common import geometry, opening, recipe
from cr1413_prepare import matched_null, selected_classes, source_corpus
from cs1464_engine import legal_rows, prefix_packet
from cl1466_engine import load_case
from ct1544_worker import ARCHIVE, OUT, WORK, matches
from ds1484_packets import legal_row, replay
from lf1458_family import make_context
from sc1409_replay_io import native_input, pin, read, text_hash, verify, write

PLANTS = ('en0', 'en1', 'fi0', 'fi1')
PILOT = PLANTS[0]
SHUFFLE = 'shuffle-360'
SEEDS = {tag: dict(text=15440000000 + j, key=15440100000 + j) for j, tag in enumerate(PLANTS)}
NULL_SEED = 15440200000
STAGE0, HARD, CLOSEOUT = 3600, 12600, 300
WORKER = Path('scripts/ct1544_worker.py')
SELF = Path('scripts/ct1544_run.py')
PLAN = OUT / 'PLAN.md'
TIES = OUT / 'TIES.json'
INPUTS = OUT / 'INPUTS.json'
COPY = Path('results/copyrung_1413_20261118')
GEOMETRY = Path('results/eyegeom_1279_20261110')
LANE3 = Path.cwd().with_name('NoitaEyePuzzle-lane3')
RESERVATION = Path('results/gate391_1542_20261121/SOURCE_RESERVATION.json')
FLOOR = 6 * (1 << 30)
awake, utc = harness.awake, harness.utc


def configure():
    harness.WORK = grading.WORK = WORK
    harness.OUT = grading.OUT = OUT
    harness.START = OUT / 'START.json'
    grading.SHUFFLE = SHUFFLE
    grading.answer = lambda label: WORK / 'answers' / f'{label.rsplit("-", 1)[0]}.json'
    harness.configure()


def start_clock():
    return read(OUT / 'START.json')['awake_clock']


def checkpoint(name, **fields):
    return harness.checkpoint(name, **fields)


def begin(number, end):
    assert awake() < end
    if number:
        for path in (PLAN, TIES, INPUTS, SELF, WORKER, OUT / 'STAGE0.json'):
            frozen = subprocess.check_output(('git', 'show', f'origin/main:{path}'))
            assert frozen == path.read_bytes(), path
        assert verify(read(OUT / 'STAGE0.json')['inputs'])
        for item in read(INPUTS)['assets']:
            asset = Path(verify(item)['path']).resolve()
            link = WORK / 'assets' / asset.name
            if not link.exists():
                link.symlink_to(asset)
            assert link.resolve() == asset
    checkpoint(f'STAGE{number}_START', status='RUNNING', awake_clock_deadline=end)


def native_job(name, cap, *argv):
    return harness.Job(name, cap, argv)


def child_job(name, cap, invoke):
    return SimpleNamespace(name=name, cap=cap, engine=None, command=lambda began: [
        str(arg) for arg in (harness.PYTHON, '-B', WORKER, *invoke(began, began + cap))])


def control_job(name, cap, action, *args):
    dest = WORK / 'outputs' / f'{name}.check.json'
    return child_job(name, cap, lambda began, stop: (action, dest, *args, *(
        (began, stop) if action == 'archive' else ())))


def input_files(label):
    base = WORK / 'inputs'
    return base / f'{label}.txt', base / f'{label}.root.txt', base / f'{label}.root.json'


def run(jobs, end, *, resume=False):
    done = harness.run_jobs(jobs, end, resume_checks=resume)
    assert set(done) == {job.name for job in jobs}
    for job in jobs:
        row = done[job.name]
        assert row['reaped'] and row['free_bytes_before'] >= FLOOR
    return done


def alias_sets(book):
    id_set = {book['id'].casefold()}
    id_set.update(f'pg:{pg}' for pg in book.get('PG_aliases', ()))
    title = unicodedata.normalize('NFKD', book['title'].casefold())
    return id_set, ''.join(c for c in title if c.isalnum())


def verify_sources():
    historical = read(GEOMETRY / 'SOURCES.json')
    books = sorted(historical['books'], key=lambda book: book['language'])
    actual = [{key: book[key] for key in ('id', 'title', 'language', 'body', 'url')} for book in books]
    assert actual == read(COPY / 'PROTOCOL.json')['books']
    assert [book['language'] for book in books] == ['en', 'en', 'fi', 'fi']
    # The public reservation catalogue supplies identities only. Do not open its roots.
    reserved = read(RESERVATION)['books'].values()
    audits = [alias_sets(book) for book in (*books, *reserved)]
    for j, (ids, title) in enumerate(audits[:4]):
        assert all(ids.isdisjoint(other_ids) and title != other_title
                   for k, (other_ids, other_title) in enumerate(audits) if k != j)
    assert len({book['body']['sha256'] for book in books}) == len(books)
    return dict(zip(PLANTS, books, strict=True)), dict(
        development_catalogue=pin(GEOMETRY / 'SOURCES.json'), reserved_identity_catalogue=pin(RESERVATION),
        prior_audit_revision=historical['audit_revision'], checks='provider IDs, Gutenberg aliases, normalized titles and distinct pinned bodies')


def known_mask(text, prefixes):
    return [row[:k] + [None] * (len(row) - k) for row, k in zip(text, prefixes, strict=True)]


def closure(crib, groups):
    mask = [row[:] for row in crib]
    for group in groups:
        values = {mask[b][t] for b, t in group if mask[b][t] is not None}
        assert len(values) <= 1
        if values:
            letter, = values
            for b, t in group:
                mask[b][t] = letter
    return mask


def save_case(label, case):
    packet, prefix_input, _ = input_files(label)
    native_input(case, packet, 1200)
    prefix_packet(case, prefix_input, 90)


def prepare():
    previous = read(ARCHIVE / 'STAGE0.json')['inputs']
    bridge = [verify(spec) for spec in (*previous['frozen_scripts'], *previous['dependencies'], *previous['runtime'])]
    assets = [verify(spec['retained']) for spec in previous['assets']]
    assert {Path(item['path']).parent for item in assets} == {Path('generated/ag1539/assets')}
    exporter = verify(previous['exporter']['retained'])
    source_books, alias_audit = verify_sources()
    protocol = read(COPY / 'PROTOCOL.json')
    geometry_pin = verify(protocol['geometry'])
    g, env = geometry(), recipe()
    groups, ties, protected = selected_classes(g, env)
    assert ties == read(COPY / 'TIES.json')['nonsingleton_classes']
    write(TIES, dict(branch='S3', lengths=g['lengths'], classes=len(groups),
                     windows=g['S3']['windows'], repaired_cells=g['S3']['edit_cells'], nonsingleton_classes=ties))
    prefixes = {n: harness.lengths(n) for n in (360, 300)}
    readers = protocol['readers']
    assert readers == list(harness.READERS)
    ring = make_context(readers)
    constructed, by_label, hashes = {}, {}, set()
    for tag, book in source_books.items():
        src = next(path for path in (Path(book['body']['path']), LANE3 / book['body']['path']) if path.is_file())
        source = verify(dict(book['body'], path=str(src)))
        body = WORK / 'sources' / f'{tag}.txt'
        shutil.copyfile(src, body)
        adjusted = dict(book, body=verify(dict(source, path=str(body))))
        text, prose = env['source'](source_corpus(adjusted), SEEDS[tag]['text'], 'P')
        key, retries = ring['keygen'](SEEDS[tag]['key'], 29)
        ct = ring['encrypt'](text, key, 29)
        assert opening(ct, g['opening_pairs'], env['lcp']) and matches(text, ties)
        assert list(map(len, ct)) == g['lengths']
        assert all(x != y for row in ct for x, y in zip(row, row[1:]))
        label = f'{tag}-360'
        answer = grading.answer(label)
        write(answer, dict(key, plaintext=text))
        answer.chmod(0o600)
        digest = text_hash(ct)
        assert digest not in hashes
        hashes.add(digest)
        constructed[tag] = dict(book=book['id'], title=book['title'], body=source, local_body=adjusted['body'],
                                ciphertext_sha256=digest, answer=pin(answer), seeds=SEEDS[tag],
                                provenance=prose, row_rejections=retries)
        for count, sizes in prefixes.items():
            crib = known_mask(text, sizes)
            effective = closure(crib, ties)
            case = case_from(dict(language=book['language'], ciphertext=ct, crib=crib, readers=readers),
                             Path('generated/ag1539/assets'))
            assert len(replay(case.packet(), read(answer))) == 1027
            label = f'{tag}-{count}'
            save_case(label, case)
            by_label[label] = dict(nominal=count, tied=sum(x is not None for row in effective for x in row),
                                   known_classes=sum(any(crib[b][t] is not None for b, t in group) for group in groups))
            if tag == PILOT and count == 360:
                shuffled, shuffle = matched_null(ct, [[-1 if x is None else x for x in row] for row in effective],
                                                 protected, NULL_SEED)
                assert opening(shuffled, g['opening_pairs'], env['lcp'])
                save_case(SHUFFLE, replace(case, ciphertext=shuffled))
                assert input_files(label)[1].read_bytes() == input_files(SHUFFLE)[1].read_bytes()
                by_label[SHUFFLE] = by_label[label].copy()
    return dict(plants=constructed, labels=by_label, prefixes=prefixes, null_seed=NULL_SEED, shuffle=shuffle,
                geometry=geometry_pin, tie_map=pin(TIES), frozen_scripts=bridge, assets=assets,
                exporter=exporter, alias_audit=alias_audit,
                copy_recipe=[pin(p) for p in (COPY / 'PROTOCOL.json', COPY / 'TIES.json',
                    Path('scripts/cr1413_prepare.py'), Path('scripts/cr1413_common.py'),
                    Path('scripts/eg1279_generator.py'), Path('scripts/eg1279_common.py'),
                    Path('scripts/eg1279_priors.py'), Path('scripts/tq1283_common.py'))])


def stage0():
    end = start_clock() + STAGE0
    begin(0, end)
    spec = prepare()
    exporter = spec['exporter']['path']
    jobs = [native_job(f'root-{label}', 90, exporter, *input_files(label)[1:], 'root') for label in spec['labels']]
    timings = run(jobs, end, resume=True)
    assert all(row['returncode'] == 0 and row['watchdog'] is None for row in timings.values())
    for label in spec['labels']:
        packet, prefix, root_file = input_files(label)
        root = read(root_file)
        assert root['status'] == 'ROOT_COMPLETE' and root['root_consistent']
        spec['labels'][label].update(packet=pin(packet), root=pin(root_file), prefix=pin(prefix))
    assert read(input_files('en0-360')[2])['root_domains'] == read(input_files(SHUFFLE)[2])['root_domains']
    write(INPUTS, spec)
    jobs = [control_job('archive', 1200, 'archive'), control_job('toys', 90, 'toys'),
            control_job('digest', 180, 'digest'), control_job('wrong', 180, 'wrong')]
    jobs.extend(control_job(f'supplied-{tag}-{count}', 100, 'supplied', tag, count)
                for tag in PLANTS for count in (360, 300))
    check_times = run(jobs, end, resume=True)
    for name, row in check_times.items():
        assert row['returncode'] == 0 and row['watchdog'] is None, (name, row)
    results = {job.name: read(WORK / 'outputs' / f'{job.name}.check.json') for job in jobs}
    ambiguity = key_ambiguity(spec)
    assert awake() < end
    checkpoint('STAGE0', status='PASS', inputs=pin(INPUTS), controls=results, timing=timings | check_times,
               planted_key_ambiguity=ambiguity)


def key_ambiguity(spec):
    """Changing an unused move row can never alter an emission or a copy tie."""
    verify(spec['tie_map'])
    groups = read(TIES)['nonsingleton_classes']
    keys = {tag: read(verify(spec['plants'][tag]['answer'])['path']) for tag in PLANTS}
    results = {}
    for tag, key in keys.items():
        case = load_case(input_files(f'{tag}-360')[0])
        plain = key['plaintext']
        absent = set(range(1, case.a)) - {letter for row in plain for letter in row}
        moves = key['T'].copy()
        alternatives = {}
        for letter in sorted(absent):
            original = moves[letter]
            alternative = next((other['T'][letter] for other in keys.values() if other['T'][letter] != original), None)
            if alternative is None:
                alternative = next(row for row in legal_rows(case.n)
                                   if row != original and legal_row(row, letter, case.readers, case.n))
            assert legal_row(alternative, letter, case.readers, case.n)
            moves[letter] = alternative
            alternatives[letter] = alternative
        assert matches(plain, groups)
        same = replay(case.packet(), dict(key, T=moves))
        assert same == replay(case.packet(), key)
        results[tag] = dict(missing_move_rows=sorted(absent), keys_at_least=2 ** len(absent),
                            alternative_rows=alternatives, replayed_messages=9)
    return results


def search(label, arm, cap, prefix):
    name = f'{prefix}-{label}-{arm}'
    packet, _, root = input_files(label)
    out = WORK / 'outputs' / f'{name}.json'
    if arm == 'tied':
        return child_job(name, cap, lambda began, stop: ('solve', packet, root, out, stop - .8, began, TIES))
    return harness.Job(name, cap, (), grading.EAGER, label)


def evaluate(jobs, end, seal_name):
    spec = read(INPUTS)
    verify(spec['tie_map'])
    for _, label, _ in jobs:
        packet, _, root = input_files(label)
        for field, path in (('packet', packet), ('root', root)):
            assert Path(verify(spec['labels'][label][field])['path']) == path
    timings = run([job for job, _, _ in jobs], end)
    groups = read(TIES)['nonsingleton_classes']
    selections = {}
    for job, label, arm in jobs:
        outcome = grading.select(job.name, label, grading.EAGER, timings[job.name])
        stats, entries, _ = outcome
        within_ties = sum(matches(row['witness']['plaintext'], groups) for row in entries)
        assert arm != 'tied' or within_ties == len(entries)
        snapshot_path = WORK / 'outputs' / f'{job.name}.json'
        snapshot = read(snapshot_path) if snapshot_path.is_file() else {}
        stats.update(arm=arm, nominal_known=spec['labels'][label]['nominal'],
                     effective_known=spec['labels'][label]['tied' if arm == 'tied' else 'nominal'],
                     distinct_legal_texts=len(entries), texts_matching_ties=within_ties,
                     initial_cnf=snapshot.get('initial_cnf'),
                     tie_clauses=snapshot.get('initial_families', {}).get('copy_ties'))
        selections[job.name] = outcome
    grading.seal(seal_name, selections)
    for _, label, _ in jobs:
        if label != SHUFFLE:
            verify(spec['plants'][label.split('-')[0]]['answer'])
    return {name: grading.grade(result) for name, result in selections.items()}


def pair(label, cap, stage):
    return [(search(label, arm, cap, stage), label, arm) for arm in ('tied', 'untied')]


def timed():
    end = start_clock() + HARD - CLOSEOUT
    begin(1, end)
    pilot = evaluate(pair(f'{PILOT}-360', 600, 'pilot'), end, 'STAGE1_INITIAL')
    tied, untied = pilot.values()
    # The first condition already covers a pair where both arms certify.
    power = tied['distinct_legal_texts'] > 0
    checkpoint('STAGE1_INITIAL', status='ADVANCE' if power else 'NO_TIED_CERTIFICATE', runs=pilot)
    if not power and untied['distinct_legal_texts'] == 0:
        checkpoint('STAGE1_RETRY_START', status='RUNNING', cap_seconds=1200)
        rows = [(search(f'{PILOT}-360', 'tied', 1200, 'retry'), f'{PILOT}-360', 'tied')]
        retry = evaluate(rows, end, 'STAGE1_RETRY')
        pilot.update(retry)
        power = next(iter(retry.values()))['distinct_legal_texts'] > 0
    checkpoint('STAGE1', status='ADVANCE' if power else 'STOP', runs=pilot, advances=power)
    if not power:
        checkpoint('STAGE2', status='GATED', reason='Tied pilot returned no certificate', runs={})
        checkpoint('STAGE3', status='GATED', reason='Main stage did not run', runs={})
        return

    begin(2, end)
    # Reserve the last 900 seconds and grading margin for the matched null.
    main_end = end - 960
    labels = PLANTS if awake() + 4 * 1200 + 30 < main_end else PLANTS[:3]
    rows = [job for tag in labels for job in pair(f'{tag}-360', 1200, 'main')]
    runs = evaluate(rows, main_end, 'STAGE2_PLANTS')
    null_rows = [(search(SHUFFLE, 'tied', 900, 'main'), SHUFFLE, 'tied')]
    runs.update(evaluate(null_rows, end, 'STAGE2_NULL'))
    hits = {arm: sum(row['hit'] for row in runs.values() if row['arm'] == arm and row['label'] != SHUFFLE)
            for arm in ('tied', 'untied')}
    wrong = sum(row['wrong_pick'] for row in runs.values())
    control = runs['main-shuffle-360-tied']
    null = bool(control['solver_snapshot'] and control['shuffle_silent'])
    success = hits['tied'] >= 3 and hits['tied'] > hits['untied'] and not wrong and null
    checkpoint('STAGE2', status='PASS' if success else 'FAIL', runs=runs, readings=hits, wrong_picks=wrong,
               silent_null=null, skipped=sorted(set(PLANTS) - set(labels)), success=bool(success))
    if hits['tied'] < 2 or awake() + 2 * 1200 + 30 >= end:
        reason = 'Fewer than two tied reads at 360' if hits['tied'] < 2 else 'Awake-time limit after reserving closeout'
        checkpoint('STAGE3', status='GATED' if hits['tied'] < 2 else 'DROPPED', reason=reason, runs={})
        return
    begin(3, end)
    rows = [(search(label, 'tied', 1200, 'lower'), label, 'tied')
            for label in (f'{tag}-300' for tag in PLANTS)]
    lower = evaluate(rows, end, 'STAGE3_SEQ')
    checkpoint('STAGE3', status='COMPLETE', runs=lower, readings=sum(row['hit'] for row in lower.values()),
               wrong_picks=sum(row['wrong_pick'] for row in lower.values()))


def cleanup():
    assert awake() < start_clock() + HARD
    keep = {'inputs', 'answers', 'certificates', 'sources'}
    kept = [pin(path) for folder in sorted(keep) for path in sorted((WORK / folder).iterdir()) if path.is_file()]
    removable = [path for path in WORK.iterdir() if path.name not in keep | {'.gitignore'}]
    removed = []
    for path in removable:
        files = [path] if path.is_file() else [item for item in path.rglob('*') if item.is_file()]
        removed.extend(dict(path=str(item), bytes=item.lstat().st_size) for item in files)
        if path.is_file():
            path.unlink()
        else:
            shutil.rmtree(path)
    checkpoint('CLEANUP', status='DONE', deleted_files=len(removed), deleted_bytes=sum(p['bytes'] for p in removed),
               deleted=removed, kept=kept, tie_map=pin(TIES), retained_bytes=sum(p['bytes'] for p in kept))


if __name__ == '__main__':
    configure()
    action = sys.argv[1]
    try:
        {'stage0': stage0, 'timed': timed, 'cleanup': cleanup}[action]()
    except Exception as error:
        checkpoint(f'{action.upper()}_ERROR', status='ERROR', error=repr(error))
        raise
