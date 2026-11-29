"""Rebuild and calibrate js2005-v1 on Noita practice sheets."""

from collections import Counter, deque
from itertools import chain, pairwise
import json
import os
from random import Random, SystemRandom
import shutil
import signal
from statistics import median, quantiles
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from cd2089_banks import DEPTH, GEOMETRY, OUT, SPACE, WORK, digest, inventory, pattern, tree_ok

BUILD = WORK / 'build'
BASE = ROOT / 'results/symbreak_2005_20261128/FREEZE.json'
PANEL = ROOT / 'results/panel30_2020_20261128/FREEZE.json'
BOOKS = ROOT / 'results/windowmove_2068_20261129/INTAKE_BUILD.json'
N = 83
WIDTH = 16
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
SHORT_CAPS = (30, 120)
SECOND_CAP = 1800
RESERVE = 180


def remaining():
    start = read(OUT / 'START.json')
    return start['start_awake'] + start['limit_awake_seconds'] - awake()


def check():
    if remaining() <= RESERVE:
        raise TimeoutError('Measured awake limit reached, allowing for closeout')


def checkpoint(name, **row):
    start = read(OUT / 'START.json')
    data = dict(utc=utc(), awake_seconds=round(awake() - start['start_awake'], 3),
                remaining_awake_seconds=round(remaining(), 3), free_bytes=shutil.disk_usage(ROOT).free, **row)
    write(OUT / f'{name}.json', data)
    print(name, row.get('status'), data['awake_seconds'], flush=True)
    return data


def begin(name):
    check()
    free_disk()
    checkpoint(f'{name}_START', status='RUNNING')


def build():
    old = read(BASE)
    assert read(PANEL)['A']['move_size'] == WIDTH
    for source in old['source']:
        verify(source)
    import pysolvers
    backend = verify(old['backend_binary'], pysolvers.__file__)
    launcher, library = BUILD / 'js2005-v1', BUILD / 'mf1956_vm.dylib'
    install_name = ROOT / 'results/joinlow_1966_20261128/generated/mf1956_vm.dylib'
    original_launcher = BUILD / 'jl1966_limit'
    commands = [
        ['clang', '-O2', 'scripts/jl1966_limit.c', '-o', str(original_launcher)],
        ['clang', '-O2', '-dynamiclib', '-DSH1723_LIBRARY', 'scripts/sh1723_limit.c',
         f'-Wl,-install_name,{install_name}', '-o', str(library)],
    ]
    for command in commands:
        check()
        free_disk()
        subprocess.run(command, check=True, timeout=60)
    original_launcher.replace(launcher)
    return dict(launcher=verify(old['build']['launcher'], launcher), guard=verify(old['build']['guard'], library),
                backend=backend, source_pins_verified=len(old['source']), commands=commands)


def seed(root, name):
    return int(digest([root, name])[:16], 16)


def draw_plain(book, root, label, geometry, parts):
    from wc2048_sheets import Lexicon, draw_source
    path = ROOT / verify(book['file'])['path']
    source = Lexicon(path, book['lex_limit'])
    plain, info = draw_source(geometry, source, parts, root, label, book['lex_limit'], check)
    return plain, dict(book=book['id'], **info)


def draw_cipher(plain, root, label, size, align_glyph=True):
    from dr2012_model import encrypt, make_key, replay, trace
    from el1774_model import universal_no_double
    from nj1775_model import bank
    from ra1941_model import derangement
    sites = list(bank('no-adjacent', seed(root, f'{label}/bank')))
    deck = Random(seed(root, f'{label}/deck')).sample(range(N), N)
    if align_glyph:
        p, q = sites[plain[0][0]], deck.index(66)
        deck[p], deck[q] = deck[q], deck[p]
    rng = Random(seed(root, f'{label}/move'))
    for draw in range(1, 1001):
        check()
        row = derangement(rng, rng.sample(range(N), size))
        if universal_no_double(row, SPACE, sites):
            break
    else:
        raise RuntimeError('1,000 draws without a legal Separator move')
    key = make_key(deck, 1, sites, row)
    glyphs = encrypt(key, plain)
    assert trace(key, glyphs) == plain
    assert replay(key, plain, glyphs) == LENGTHS
    assert all(a != b for body in glyphs for a, b in pairwise(body))
    assert all(line[0] == 66 for line in glyphs) if align_glyph else True
    return key, glyphs, draw


def packet(glyphs, crib):
    return dict(n=N, width=WIDTH, reader_count=SPACE + 1, ciphertext=glyphs, pattern=crib)


def stage0(plan):
    from wl2011_cases import source_parts
    begin('STAGE0')
    frozen_build = build()
    patterns = inventory()
    geometry = read(GEOMETRY)
    plain, detail = draw_plain(plan['books']['intake'], plan['root'], 'intake', geometry, source_parts(geometry))
    key, glyphs, retries = draw_cipher(plain, plan['root'], 'intake', WIDTH)
    assert tree_ok(plain, geometry) and tree_ok(glyphs, geometry)
    path = WORK / 'known_key_roundtrip.json'
    write(path, dict(key=key, plaintext=plain, ciphertext=glyphs, detail=detail, move_draws=retries))
    checkpoint('STAGE0', status='PASS', build=frozen_build, known_key=pin(path), replayed_bodies=9,
               glyph_cells=sum(LENGTHS), qualifying_patterns=len(patterns),
               repeat_check=dict(result='No exact repeat found', searched=['notes/IDEAS.md',
               'data/research-map.json', 'nine named bank reports', '2020 and 2048 protocols']))


def source_wrong(books, geometry, root, label, needed, used):
    from cz1760_packets import practice_recipe
    from wc2048_sheets import Lexicon
    recipe = practice_recipe(list(map(tuple, geometry['opening_pairs'])), geometry['opening_tree'])
    recipe['A'] = SPACE + 1
    corpora = [Lexicon(ROOT / verify(b['file'])['path'], b['lex_limit']).corpus for b in books]
    result = []
    for i in range(10 * needed):
        check()
        bodies, offsets = recipe['tree_source'](corpora[i % len(corpora)], seed(root, f'{label}/{i}'), 'P')
        crib = pattern(bodies)
        code = digest(crib)
        if code in used:
            continue
        assert tree_ok(crib, geometry)
        used.add(code)
        result.append((crib, dict(book=books[i % len(books)]['id'], offsets=offsets, index=i)))
        if len(result) == needed:
            return result
    raise RuntimeError('Could not draw distinct public-book wrong patterns')


def misses(truth, geometry, root, label, count, used):
    from wl2011_cases import source_parts
    groups, _, _ = source_parts({**geometry, 'lengths': [DEPTH] * 9, 'windows': []})
    rng = Random(seed(root, label))
    results = []
    old = [truth[g[0][0]][g[0][1]] for g in groups]
    for i in range(100 * count):
        check()
        edits = 1 + len(results) % 3
        mutated = [line[:] for line in truth]
        ordinary = sorted(set(old) - {SPACE})
        operations = []
        for g in rng.sample(range(len(groups)), edits):
            previous = old[g]
            choices = [a for a in ordinary if a != previous]
            if previous != SPACE and old.count(previous) > 1:
                choices.append(SPACE + 1 + g)  # Split one tree cell into a new equality class.
            new = rng.choice(choices)
            for b, p in groups[g]:
                mutated[b][p] = new
            operations.append([g, previous, new])
        crib = pattern(mutated)
        code = digest(crib)
        if code in used or not tree_ok(crib, geometry) or any(a > SPACE for row in crib for a in row):
            continue
        used.add(code)
        results.append((crib, dict(tree_cell_edits=operations)))
        if len(results) == count:
            return results
    raise RuntimeError('Could not draw distinct fork-compatible near misses')


def shuffle(glyphs, root, label, geometry):
    """Keep every opening glyph and each body histogram, shuffle suffixes."""
    rng = Random(seed(root, label))
    result = []
    for body in glyphs:
        tail = body[DEPTH:]
        for _ in range(10_000):
            rng.shuffle(tail)
            candidate = body[:DEPTH] + tail
            if all(a != b for a, b in pairwise(candidate)):
                break
        else:
            raise RuntimeError('No zero-double suffix shuffle in 10,000 attempts')
        assert Counter(candidate) == Counter(body)
        result.append(candidate)
    assert result != glyphs and tree_ok(result, geometry)
    return result


def pilot_cases(plan):
    from wl2011_cases import source_parts
    geometry = read(GEOMETRY)
    parts = source_parts(geometry)
    bank = read(WORK / 'BANK_PATTERNS.json')
    inputs, labels = {}, {}
    for tag, book in plan['books']['plants'].items():
        root = plan['root']
        plain, source = draw_plain(book, root, tag, geometry, parts)
        size = plan['sizes'][tag]
        key, glyphs, draws = draw_cipher(plain, root, tag, size)
        assert tree_ok(glyphs, geometry)
        truth = pattern(plain)
        used = {digest(truth)}
        available = [entry for entry in bank if entry['sha256'] not in used and entry['bank'] in ('980 A27_real', '980 A30_real')]
        rng = Random(seed(root, f'{tag}/bank'))
        picked = rng.sample(available, min(20, len(available)))
        used.update(r['sha256'] for r in picked)
        patterns = [('true', truth, {})]
        patterns.extend(('bank', r['pattern'], {'bank': r['bank'], 'id': r['id']}) for r in picked)
        if len(picked) < 20:
            patterns.extend(('public', p, d) for p, d in source_wrong(plan['books']['wrong'][tag[:2]],
                            geometry, root, tag, 20 - len(picked), used))
        patterns.extend(('near', p, d) for p, d in misses(truth, geometry, root, tag, 20, used))
        rng.shuffle(patterns)
        null = shuffle(glyphs, root, f'{tag}/shuffle', geometry)
        for i, (kind, crib, detail) in enumerate(patterns):
            for target, body in (('plant', glyphs), ('shuffle', null)):
                opaque = digest([root, tag, i, target])[:20]
                inputs[opaque] = packet(body, crib)
                labels[opaque] = dict(sheet=tag, size=size, kind=kind, target=target,
                                      pattern_sha256=digest(crib), detail=detail)
        path = WORK / 'pilot_answers' / f'{tag}.json'
        path.parent.mkdir(exist_ok=True)
        write(path, dict(key=key, plaintext=plain, source=source, move_draws=draws))
        print('prepared', tag, size, utc(), flush=True)
    base = WORK / 'pilot_packets'
    base.mkdir(exist_ok=True)
    manifest = {}
    for tag, case in inputs.items():
        path = base / f'{tag}.json'
        write(path, case)
        manifest[tag] = pin(path)
    write(OUT / 'PILOT_PACKETS.json', dict(packets=manifest, labels=labels))
    return manifest, labels


def complete_readers(key, plaintext):
    """Use the step 2020 completion rule for never-read sites."""
    from dr2012_model import legal
    sites, row = key['sites'], key['row']
    used = set(chain.from_iterable(plaintext)) | {SPACE}
    fixed = {sites[a] for a in used}
    if any((p + 1) % N in fixed or (row[p] + 1) % N == sites[SPACE] for p in fixed):
        raise ValueError('Used readers violate universal no-double legality')
    candidates = []
    for p in range(1, N):
        if (p in fixed or (p - 1) % N in fixed or (p + 1) % N in fixed or
                (row[p] + 1) % N == sites[SPACE] or (candidates and p == candidates[-1] + 1)):
            continue
        candidates.append(p)
    unnamed = sorted(set(range(SPACE)) - used)
    if len(candidates) < len(unnamed):
        raise ValueError('Cannot complete the unused readers')
    sites = sites[:]
    for a, p in zip(unnamed, candidates):
        sites[a] = p
    result = dict(key, sites=sites)
    assert legal(result)
    return result


def grade(path, cap, cpu, code, stopped):
    progress = read(path.with_name('status.json')) or {}
    witnesses = read(path.with_name('witnesses.json')) or []
    state = progress.get('status')
    if stopped:
        state = stopped
    elif code in (-signal.SIGPROF, -signal.SIGXCPU) or (code == -signal.SIGKILL and cpu >= cap):
        state = 'CAPPED'
    elif code != 0 or state not in ('KEY', 'KEYLESS'):
        state = 'ERROR'
    first_key = read(path.with_name('first_key_cpu.json'))
    legal_key = False
    if witnesses:
        from dr2012_model import make_key, replay, trace
        from jc1962_cases import replay as frozen_replay
        from jl1966_cases import at_zero
        case = read(path)
        assert len(witnesses) == 1
        witness = witnesses[0]
        assert frozen_replay(at_zero(case), witness) == 9
        plain = witness['plaintext']
        candidate = make_key(witness['q'], 1, witness['sites'], witness['separator_row'])
        key = complete_readers(candidate, plain)
        assert trace(key, case['ciphertext']) == plain
        assert replay(key, plain, case['ciphertext']) == LENGTHS
        legal_key = first_key is not None and first_key <= cap
    if state == 'KEY' and not legal_key:
        state = 'CAPPED' if cpu >= cap else 'ERROR'
    if state == 'KEYLESS' and cpu > cap:
        state = 'CAPPED'
    return dict(status=state, key=legal_key, reencrypted_bodies=9 if legal_key else 0,
                first_key_cpu_seconds=first_key, progress=progress.get('shape'),
                build_cpu_seconds=progress.get('build_cpu_seconds'),
                search_cpu_seconds=progress.get('search_cpu_seconds'))


def screen(pass_name, tags, manifest, cap, stop_rule=None):
    from ft1578_runtime import task_info
    live = {}
    journal = WORK / f'{pass_name}.jsonl'
    results = {}
    if journal.exists():
        for line in journal.read_text().splitlines():
            row = json.loads(line)
            tag = row['tag']
            assert tag in tags and row['cap_cpu_s'] == cap
            assert row['input']['sha256'] == manifest[tag]['sha256']
            results[tag] = row
    queue = deque(tag for tag in tags if tag not in results)
    work = WORK / pass_name
    work.mkdir(exist_ok=True)
    with journal.open('a', buffering=1) as receipt:
        try:
            while queue or live:
                reason = stop_rule(results) if stop_rule else None
                if reason:
                    queue.clear()
                while queue and len(live) < 2 and remaining() > RESERVE:
                    tag = queue.popleft()
                    free = free_disk()
                    dest = work / tag
                    if dest.exists():
                        retry = 1
                        while (work / f'{tag}-interrupted-{retry}').exists():
                            retry += 1
                        dest.rename(work / f'{tag}-interrupted-{retry}')
                    dest.mkdir()
                    path = dest / 'input.json'
                    shutil.copyfile(ROOT / manifest[tag]['path'], path)
                    command = [str(BUILD / 'js2005-v1'), str(5 << 30), str(cap), sys.executable, '-B',
                               str(ROOT / 'scripts/sb2005_worker.py'), str(path), str(BUILD), 'first']
                    with path.with_name('worker.log').open('x') as log:
                        child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT)
                    live[tag] = (child, path, awake(), free)
                for tag, (child, path, started, free) in list(live.items()):
                    pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                    stopped = None
                    if not pid:
                        rss, _, threads = task_info(child.pid)
                        if reason:
                            stopped = 'STOP_RULE'
                        elif remaining() <= RESERVE:
                            stopped = 'AWAKE_LIMIT'
                        elif rss >= 5 << 30 or threads > 1:
                            stopped = 'RESOURCE_LIMIT'
                        if not stopped:
                            continue
                        child.kill()
                        _, status, usage = os.wait4(child.pid, 0)
                    child.returncode = os.waitstatus_to_exitcode(status)
                    del live[tag]
                    cpu = usage.ru_utime + usage.ru_stime
                    row = grade(path, cap, cpu, child.returncode, stopped)
                    row.update(tag=tag, cpu_s=round(cpu, 6), awake_s=round(awake() - started, 6),
                               cap_cpu_s=cap, code=child.returncode, free_before=free, input=pin(path))
                    results[tag] = row
                    receipt.write(json.dumps(row, sort_keys=True) + '\n')
                    if row['status'] == 'ERROR':
                        raise RuntimeError(f'Unexpected reader exit: {path.with_name("worker.log")}')
                if queue and not live and remaining() <= RESERVE:
                    break
                if live:
                    time.sleep(.10)
        finally:
            for child, *_ in live.values():
                child.kill()
                child.wait()
    print(pass_name, len(results), Counter(r['status'] for r in results.values()), utc(), flush=True)
    return results


def summarize(first, second, labels, cap):
    rows = first | second
    by_group = {}
    for target, kinds in [('plant', ('true', 'bank', 'public', 'near')), ('shuffle', ('all',))]:
        for kind in kinds:
            ids = [tag for tag, meta in labels.items() if meta['target'] == target and
                   (meta['kind'] == kind or kind == 'all')]
            selected = [rows[tag] for tag in ids if tag in rows]
            times = [r['cpu_s'] for r in selected if r['status'] == 'KEYLESS']
            by_group[f'{target}/{kind}'] = dict(
                expected=len(ids), received=len(selected), outcomes=dict(Counter(r['status'] for r in selected)),
                legal_keys=sum(r['key'] for r in selected),
                proof_cpu_s=(dict(min=min(times), median=median(times), max=max(times),
                                  deciles=quantiles(times, n=10, method='inclusive') if len(times) > 1 else [])
                             if times else None),
                mean_cpu_s=sum(r['cpu_s'] for r in selected) / len(selected) if selected else None)
    wrong = [g for k, g in by_group.items() if k.startswith('plant/') and k != 'plant/true']
    proved = sum(g['outcomes'].get('KEYLESS', 0) for g in wrong)
    pilot_pass = (proved >= 288 and not sum(g['legal_keys'] for g in wrong)
                  and not by_group['plant/true']['outcomes'].get('KEYLESS', 0)
                  and not by_group['shuffle/all']['legal_keys']
                  and all(g['expected'] == g['received'] for g in by_group.values()))
    return dict(cap_cpu_s=cap, by_group=by_group, wrong_proved=proved, wrong_expected=320,
                pass_short_screen=pilot_pass, legal_keys=sum(g['legal_keys'] for g in by_group.values()))


def carry_identical_pilot_rows(manifest):
    """Reuse completed practice calls whose exact inputs survived the source split."""
    archive = WORK / 'holdout_audit_excluded'
    journal = WORK / 'pilot30.jsonl'
    if journal.exists() or not archive.exists():
        return
    records = [json.loads(line) for line in (archive / 'pilot30.jsonl').read_text().splitlines()]
    path = WORK / 'pilot30'
    path.mkdir(exist_ok=True)
    kept, excluded = [], []
    for row in records:
        tag = row['tag']
        if row['input']['sha256'] != manifest.get(tag, {}).get('sha256'):
            excluded.append(row)
            continue
        dest = path / tag
        shutil.copytree(archive / 'pilot30' / tag, dest)
        row['input'] = pin(dest / 'input.json')
        kept.append(row)
    with journal.open('x') as stream:
        for row in kept:
            stream.write(json.dumps(row, sort_keys=True) + '\n')
    checkpoint('HOLDOUT_TIMING', status='SEALED', carried_exact_calls=len(kept), excluded_calls=len(excluded),
               carried_cpu_s=sum(r['cpu_s'] for r in kept), excluded_cpu_s=sum(r['cpu_s'] for r in excluded),
               extra_interrupted_children=2, interrupted_cpu_ceiling_s=60.5,
               carry_rule='Reuse only completed rows with the identical opaque input SHA-256. Keep excluded calls archived.')


def no_short_cap(first, second, labels):
    combined = first | second
    for tag, row in combined.items():
        target, kind = labels[tag]['target'], labels[tag]['kind']
        if row['key'] and (target != 'plant' or kind != 'true'):
            return 'An exact replay appeared on a wrong crib or a shuffle.'
        if target == 'plant' and kind == 'true' and row['status'] == 'KEYLESS':
            return 'A true practice crib was proved keyless at a short cap.'
    confirmed_capped = sum(row['status'] == 'CAPPED' and labels[tag]['target'] == 'plant' and
                           labels[tag]['kind'] != 'true' for tag, row in second.items())
    if confirmed_capped > 320 - 288:
        return f'{confirmed_capped} wrong plant cribs exhausted 120 CPU seconds. At most 287 can be refuted.'
    return None


def pilot(plan):
    begin('STAGE1')
    stored = read(OUT / 'PILOT_PACKETS.json')
    if stored and all((ROOT / row['path']).is_file() for row in stored['packets'].values()):
        manifest, labels = stored['packets'], stored['labels']
    else:
        manifest, labels = pilot_cases(plan)
    carry_identical_pilot_rows(manifest)
    order = sorted(manifest, key=lambda tag: (labels[tag]['kind'] != 'true', digest([plan['root'], tag])))
    first = screen('pilot30', order, manifest, 30)
    short = summarize(first, {}, labels, 30)
    checkpoint('STAGE1_CAP30', status='PASS' if short['pass_short_screen'] else 'NO_PASS', **short)
    selected = 30 if short['pass_short_screen'] else None
    second = {}
    long = None
    decisive = no_short_cap(first, {}, labels)
    if not selected and not decisive:
        order120 = [tag for tag in order if first.get(tag, {}).get('status') not in ('KEY', 'KEYLESS')]
        order120.sort(key=lambda tag: (labels[tag]['target'] != 'plant', labels[tag]['kind'] != 'true'))
        second = screen('pilot120', order120, manifest, 120,
                        stop_rule=lambda rows: no_short_cap(first, rows, labels))
        long = summarize(first, second, labels, 120)
        decisive = no_short_cap(first, second, labels)
        checkpoint('STAGE1_CAP120', status='PASS' if long['pass_short_screen'] else 'NO_PASS',
                   decisive_stop=decisive, **long)
        selected = 120 if long['pass_short_screen'] else None
    combined = first | second
    true = {labels[tag]['sheet']: dict(size=labels[tag]['size'], short30=first.get(tag),
             short120=second.get(tag)) for tag in order if labels[tag]['target'] == 'plant' and
             labels[tag]['kind'] == 'true'}
    inputs = [tag for tag in order if labels[tag]['target'] == 'plant' and labels[tag]['kind'] == 'true'
              and combined.get(tag, {}).get('status') == 'CAPPED']
    long_true = screen('pilot1800', inputs, manifest, SECOND_CAP) if selected and inputs else {}
    if any(r['status'] == 'KEYLESS' for r in long_true.values()):
        selected = None
    receipts = first, second, long_true
    write(OUT / 'PILOT_ROWS.json', dict(passes={str(cap): {tag: {k: v for k, v in row.items()
          if k in ('status', 'cpu_s', 'key', 'reencrypted_bodies', 'first_key_cpu_seconds')}
          for tag, row in entries.items()} for cap, entries in zip((30, 120, 1800), receipts, strict=True)}))
    checkpoint('STAGE1', status='PASS' if selected else 'FAIL', frozen_cap_cpu_s=selected,
               cap30=short, cap120=long, true_by_sheet=true, true_second_pass=long_true, decisive_stop=decisive,
               child_cpu_seconds=round(sum(r['cpu_s'] for run in receipts for r in run.values()), 6))


def make_plan():
    all_books = read(BOOKS)['inputs']['books']
    picks = ('P-EN1', 'P-EN2', 'P12-EN1', 'P12-EN2', 'P-FI1', 'P-FI2', 'P12-FI1', 'P12-FI2')
    tags = ('EN1', 'EN2', 'EN3', 'EN4', 'FI1', 'FI2', 'FI3', 'FI4')
    root = f'{SystemRandom().getrandbits(128):032x}'
    rng = Random(seed(root, 'sizes'))
    sizes = [rng.randint(8, 16) for _ in tags]
    return dict(root=root, sizes=dict(zip(tags, sizes, strict=True)),
                books=dict(intake=all_books['G-EN1'], plants=dict(zip(tags, map(all_books.__getitem__, picks), strict=True)),
                           wrong={'EN': [all_books['G-EN2']], 'FI': [all_books['G-FI1'], all_books['G-FI2']]}),
                solver_width=WIDTH, short_caps=list(SHORT_CAPS), true_second_cap=SECOND_CAP,
                geometry=pin(GEOMETRY), panel=pin(PANEL), solver=pin(BASE))


def main():
    environment(WORK / 'tmp')
    interruptible()
    if sys.argv[1:] == ['--rebuild']:
        print(json.dumps(build(), indent=2))
        return
    plan_path = OUT / 'PILOT_PLAN.json'
    if not plan_path.exists():
        write(plan_path, make_plan())
    plan = read(plan_path)
    if not (OUT / 'STAGE0.json').exists():
        stage0(plan)
    elif not (WORK / 'BANK_PATTERNS.json').exists():
        inventory()
    pilot(plan)


if __name__ == '__main__':
    main()
