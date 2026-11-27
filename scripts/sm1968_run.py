"""Freeze, replay and measure the shared-space-move opening experiment."""

import argparse
from collections import Counter
from fractions import Fraction
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import resource
from shutil import disk_usage
from statistics import median
import subprocess
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

from mk1961_practice import build_template
from nc1957_model import audit
from nc1957_run import NAMES, ROOT, digest, file_hash, git, parse, read, utc, write
from os1967_cases import ARMS, CORPORA, KS, control, plant, space_masks, words
from os1967_filter import Census, weighted_histogram
from os1967_run import opening_labels, setup
from sm1968_portfolio import Checker, arm_result
from sm1968_toys import verify

OUT = ROOT / 'results/spacemove_1968_20261128'
GEN = OUT / 'generated'
OLD = ROOT / 'results/opensched_1967_20261128'
RULE = OUT / 'RULE.json'
AMENDMENT = OUT / 'REFREEZE.json'
RUNNER = 'scripts/sm1968_run.py'
PRACTICE = OUT / 'PRACTICE.json'
LIBRARY = GEN / 'sm1968.dylib'
RULE_REL = str(RULE.relative_to(ROOT))
RULE_1967 = OLD / 'RULE.json'
EYE = 'data/derived/trigrams.csv'
OWN = tuple(f'scripts/sm1968_{name}.py' for name in ('portfolio', 'run', 'toys', 'handoff'))
PINS = (*OWN, 'scripts/sm1968_filter.cpp', str((OUT / 'PROOF.md').relative_to(ROOT)),
        *(str((OLD / name).relative_to(ROOT)) for name in
          ('RULE.json', 'STAGE1.json', 'STAGE2.json', 'REPRODUCE.md')),
        *(f'scripts/{name}.py' for name in
          ('os1967_cases', 'os1967_run', 'os1967_filter', 'os1967_toys', 'mk1961_practice',
           'nc1957_decks', 'nc1957_geometry', 'nc1957_model', 'nc1957_run', 'cz1759_model',
           'el1774_model', 'fm1577_common', 'nj1775_model', 'ra1941_model')),
        *CORPORA.values())
LIMITS = {'12': dict(EN12=1250000, FI12=180000, FI16=180000),
          '18': dict.fromkeys(ARMS, 60000), '24': dict.fromkeys(ARMS, 25000)}
FAILURE = {'1': 'forced_reader_bank', '2': 'shared_move_arc_or_edge',
           '3': 'shared_support', '4': 'space_card_destination'}
CAPS = dict(awake_seconds=10800, per_arm_process_cpu_seconds=85,
            per_sheet_process_cpu_seconds=150, pilot_process_cpu_seconds=5400,
            eye_process_cpu_seconds=150, memory_bytes=5 * 2**30, workers=2)


def elapsed():
    return clock_gettime(CLOCK_UPTIME_RAW) - start['start_awake']


def peak_rss():
    amount = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return amount if sys.platform == 'darwin' else amount * 1024


def tick():
    if peak_rss() >= CAPS['memory_bytes'] - 512 * 2**20:
        raise MemoryError('RSS guard reached 4.5 GiB of the 5 GiB budget')
    if elapsed() >= CAPS['awake_seconds']:
        raise TimeoutError('Three-hour measured awake limit')


def receipt(name, **fields):
    path = OUT / f'{name}.json'
    write(path, dict(utc=utc(), awake_seconds=round(elapsed(), 4),
                     process_cpu_seconds=round(process_time(), 6), peak_rss_bytes=peak_rss(), **fields))
    print(name, fields.get('status'), round(elapsed(), 2), flush=True)


def bounded():
    tick()
    try:
        resource.setrlimit(resource.RLIMIT_AS, (CAPS['memory_bytes'], CAPS['memory_bytes']))
    except (ValueError, OSError):
        if sys.platform != 'darwin':
            raise
        print('Darwin declined RLIMIT_AS; using the per-process RSS guard', flush=True)
    else:
        assert resource.getrlimit(resource.RLIMIT_AS)[0] <= CAPS['memory_bytes']


def build():
    tick()
    subprocess.run(['clang++', '-std=c++17', '-O3', '-Wall', '-Wextra', '-Werror', '-dynamiclib',
                    str(ROOT / 'scripts/sm1968_filter.cpp'), '-o', str(LIBRARY)],
                   cwd=ROOT, check=True, timeout=120)


def freeze():
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    build()
    frozen_old = read(RULE_1967)
    fresh = {lang: [int.from_bytes(sha256(f'spacemove-1968-v1/{lang}/{i}'.encode()).digest()[:8], 'big')
                    for i in range(1, 3)] for lang in CORPORA}
    checks = verify(Checker(LIBRARY), 19680000, tick)
    receipt('STAGE1', status='PASSED', raw_eye_reads=0, toy_decks=len(checks),
            toy_results=checks, totals={key: sum(row[key] for row in checks) for key in
                                      ('candidates', 'baseline', 'new', 'physical_moves')})
    tick()
    receipt('RULE', status='FROZEN_BEFORE_PRACTICE_AND_EYE', raw_eye_reads=0,
            model=frozen_old['law'], geometry=frozen_old['geometry'], framing=frozen_old['framing'],
            proof='PROOF.md', checker='compiled exact necessary tests, with a greedy lower bound for common support',
            first_failure_codes=FAILURE, priors=frozen_old['prior'], depths=list(KS),
            rank_order=frozen_old['count'], top_n=LIMITS, caps=CAPS, toy_seed=19680000,
            policy='Keep each schedule rejected by none of the tests in the checked top-N. '
                   'Keep all unchecked schedules. Do not complete a key, guess letters or fit to the Eyes. '
                   'Compute exact integer count and 0.8**cost weight by subtracting rejected bins '
                   'from the full step 1967 histogram. Report checked-prefix results and tail size. '
                   'Normalize new weight to full step 1967 survivor weight. Use exact 50/90% '
                   'guess counts of the whole retained portfolio, and check true masks separately.',
            practice=dict(legacy_seeds=frozen_old['seeds'], fresh_seeds=fresh,
                          design='Eight step 1967 plants, eight W4, eight L1249, and two new plants per language.',
                          replay_checksum=read(OLD / 'STAGE1.json')['practice_sha256']),
            pruning_gate='A depth of 12 or 18 and a prior need all 12 completed plants, '
                         'true schedule retained on all plants at every depth and prior, and '
                         'median retained weight at most one tenth of full step 1967 weight. '
                         'The unchecked tail contributes in full. Otherwise stop before Eye access.',
            discrimination_gate='At a depth and prior with all true plant ranks inside the checked prefix, '
                                 'at least six complete zero-survivor prefixes in each control arm '
                                 'are required. A complete full-portfolio zero also counts. '
                                 'Capped rows do not count as zeros.',
            eye=frozen_old['eye'],
            reading_rules='Stage 0 published top-ten handoff replay uses only the old generator. '
                          'New conditions are first run on the Eye labels only in Stage 4, following '
                          'the pruning gate. Open the pinned raw CSV once and verify its Git blob '
                          'from those bytes. Use opening lengths only. Full zero excludes within '
                          'the frozen length and framing assumptions. Positive counts are portfolio '
                          'sizing, with exploratory support allowed only under the paired gate. '
                          'A bounded prefix zero is not a family exclusion. Capped or incomplete is unknown.',
            prior_eye_exposure='Step 1967 public geometry, counts, priors, prior ranks and required historical '
                               'top-ten replay; no new shared-move filter applied before the gate.',
            source_pins={path: file_hash(path) for path in PINS}, python=sys.version.split()[0])


def amend():
    assert not PRACTICE.exists() and not (OUT / 'STAGE2_START.json').exists()
    protocol = read(RULE)
    try:
        resource.setrlimit(resource.RLIMIT_AS, (CAPS['memory_bytes'], CAPS['memory_bytes']))
    except (ValueError, OSError) as exc:
        failure = str(exc)
    else:
        raise RuntimeError('Expected the original Darwin RLIMIT_AS failure')
    receipt('REFREEZE', status='RESOURCE_GUARD_ONLY_BEFORE_PRACTICE_AND_EYE',
            raw_eye_reads=0, pilot_started=False, rule_sha256=file_hash(RULE_REL),
            original_runner_sha256=protocol['source_pins'][RUNNER],
            revised_runner_sha256=file_hash(RUNNER),
            original_precheck_error=f'{sys.platform} RLIMIT_AS: {failure}',
            change='Keep the 5 GiB memory budget. When Darwin refuses RLIMIT_AS, check '
                   'self peak RSS at normal ticks and terminate at 4.5 GiB for headroom. '
                   'Record the largest RSS for each sheet and stage. Rule, schedule '
                   'checks, caps, inputs, seeds, gates and estimates are unchanged.')


def frozen():
    protocol = read(RULE)
    amendment = read(AMENDMENT)
    assert protocol['top_n'] == LIMITS and protocol['caps'] == CAPS and protocol['eye']['path'] == EYE
    assert amendment['rule_sha256'] == file_hash(RULE_REL)
    assert amendment['original_runner_sha256'] == protocol['source_pins'][RUNNER]
    pins = {**protocol['source_pins'], RUNNER: amendment['revised_runner_sha256']}
    assert all(file_hash(path) == pin for path, pin in pins.items())
    rule_commit = git('log', '-n', '1', '--format=%H', '--', RULE_REL)
    amended_path = str(AMENDMENT.relative_to(ROOT))
    commit = git('log', '-n', '1', '--format=%H', '--', amended_path)
    assert git('rev-parse', f'{rule_commit}:{RULE_REL}') == git('hash-object', RULE_REL)
    assert git('rev-parse', f'{commit}:{amended_path}') == git('hash-object', amended_path)
    for path in (*OWN, 'scripts/sm1968_filter.cpp', str((OUT / 'PROOF.md').relative_to(ROOT))):
        assert git('rev-parse', f'{commit}:{path}') == git('hash-object', path)
    return protocol, commit


def generate(protocol):
    if PRACTICE.exists():
        return read(PRACTICE)
    old = read(RULE_1967)
    frame = setup(old)
    template = build_template(frame, tick)
    corpora = {lang: words(ROOT / path) for lang, path in CORPORA.items()}
    legacy, results = [], []
    for seeds, is_fresh in ((protocol['practice']['legacy_seeds'], False), (protocol['practice']['fresh_seeds'], True)):
        # Prior JSON was serialized with sorted keys, which defines the historical packet order.
        for kind, draws in sorted(seeds.items()):
            for i, seed in enumerate(draws, 1):
                tick()
                cipher, ranks, info = (plant(frame, corpora[kind], seed, tick) if kind in CORPORA
                                       else control(frame, kind, template, seed, tick))
                glyphs = opening_labels(cipher)
                tag = f'{kind}-fresh-{i}' if is_fresh else f'{kind}-{i}'
                row = dict(tag=tag, kind=kind, glyphs=glyphs, info=info, source_masks=space_masks(ranks, max(KS)),
                           cipher_sha256=digest(cipher), opening_sha256=digest(glyphs))
                if not is_fresh:
                    legacy.append(row)
                results.append(dict(row, seed=seed, fresh=is_fresh, key_roundtrip_bodies=len(cipher),
                                    key_roundtrip_cells=sum(map(len, cipher))))
    payload = (json.dumps(legacy, indent=2, sort_keys=True) + '\n').encode()
    actual = sha256(payload).hexdigest()
    assert actual == protocol['practice']['replay_checksum']
    write(PRACTICE, results)
    return results


def membership(cases, protocol):
    checker = Checker(LIBRARY)
    rows = []
    for case in cases:
        if case['kind'] not in CORPORA:
            continue
        for k in KS:
            tick()
            panel = [body[:k] for body in case['glyphs']]
            truth = [mask & ((1 << k) - 1) for mask in case['source_masks']]
            native = checker.panel(panel)(truth)
            for arm in ARMS:
                c = Census(panel, protocol['priors'][arm]['costs'], tick)
                try:
                    old = c.contains(truth)
                finally:
                    c.clear()
                rows.append(dict(tag=case['tag'], k=k, arm=arm, step1967=old, new_code=native))
                if not old or native:
                    receipt('PLANT_FAILURE', status='STOP_BEFORE_EYE', checks=rows, raw_eye_reads=0)
                    raise RuntimeError(f'Planted schedule lost on {case["tag"]}/{k}/{arm}')
    return rows


def sheet(case, protocol, checker, pilot_cap):
    started = process_time()
    rows = []
    for k in KS:
        panel = [body[:k] for body in case['glyphs']]
        check = checker.panel(panel)
        truth = ([mask & ((1 << k) - 1) for mask in case['source_masks']]
                 if case.get('kind') in CORPORA else None)
        for arm in ARMS:
            tick()
            arm_started = process_time()
            arm_cap = min(arm_started + CAPS['per_arm_process_cpu_seconds'],
                          started + CAPS['per_sheet_process_cpu_seconds'], pilot_cap)

            def guard():
                tick()
                if process_time() >= arm_cap:
                    raise TimeoutError('Frozen CPU cap')

            try:
                result = arm_result(panel, protocol['priors'][arm]['costs'], LIMITS[str(k)][arm],
                                    check, guard, truth)
                row = dict(status='DONE', **result)
            except TimeoutError as error:
                row = dict(status='CAPPED', reason=str(error), cpu_seconds=round(process_time() - arm_started, 6))
            rows.append(dict(tag=case['tag'], kind=case.get('kind', 'Eye'), k=k, arm=arm, peak_rss_bytes=peak_rss(), **row))
    return rows


def partial(index, cases, protocol, checker, resume=False):
    pilot_cap = process_time() + CAPS['pilot_process_cpu_seconds'] / 2
    for case in cases[index::2]:
        tick()
        scratch = GEN / f'pilot_{case["tag"]}.json'
        if resume and scratch.exists():
            continue
        assert not scratch.exists()
        rows = sheet(case, protocol, checker, pilot_cap)
        write(scratch, rows)
        print(case['tag'], round(sum(row['cpu_seconds'] for row in rows), 3), flush=True)


def worker(index):
    bounded()
    protocol, _ = frozen()
    cases = read(PRACTICE)
    partial(index, cases, protocol, Checker(LIBRARY))


def baseline_parity(rows):
    previous = {(r['tag'], r['k'], r['arm']): r for r in read(OLD / 'STAGE2.json')['rows']}
    comparisons = 0
    for r in rows:
        prev = previous.get((r['tag'], r['k'], r['arm']))
        if prev and r['status'] == prev['status'] == 'DONE':
            assert prev['survivors'] == r['survivors_1967'] and prev['guesses'] == r['guesses_1967']
            if r['kind'] in CORPORA:
                assert prev['true_rank'] == r['planted_rank_1967']
            r['prior_weight_1967_vs_word_tree'] = prev['prior_mass_kept']
            r['prior_weight_kept_vs_word_tree'] = prev['prior_mass_kept'] * r['prior_share_kept']
            comparisons += 1
    return comparisons


def exact_fraction(row):
    original = dict(row['score_histogram_1967'])
    rejected = dict(row['score_histogram_rejected'])
    a = [original.get(score, 0) for score in range(max(original, default=-1) + 1)]
    b = [n - rejected.get(i, 0) for i, n in enumerate(a)]
    return Fraction(sum(weighted_histogram(b)[0]), sum(weighted_histogram(a)[0]))


def gates(rows):
    result = []
    for k in KS:
        for arm in ARMS:
            eligible = [r for r in rows if (r['k'], r['arm'], r['status']) == (k, arm, 'DONE')]
            plants = [r for r in eligible if r['kind'] in CORPORA]
            coverage = median(exact_fraction(r) for r in plants) if plants else None
            raw = Counter(r['kind'] for r in eligible if not r['checked_survived'])
            full = Counter(r['kind'] for r in eligible if not r['survivors_kept'])
            ranks = sum(r['planted_rank_1967'] <= r['checked'] for r in plants)
            zeros = {name: (raw[name] if ranks == 12 else full[name]) for name in ('W4', 'L1249')}
            result.append(dict(k=k, arm=arm, completed_plants=len(plants), planted_ranks_in_checked_prefix=ranks,
                               median_prior_share_kept=None if coverage is None else float(coverage),
                               checked_zero_counts={name: raw[name] for name in zeros},
                               full_zero_counts={name: full[name] for name in zeros},
                               pruning=k in (12, 18) and len(plants) == 12 and coverage <= Fraction(1, 10),
                               discrimination=len(plants) == 12 and all(count >= 6 for count in zeros.values())))
    return result


def write_histograms(rows, prefix):
    for k in KS:
        pairs = []
        for row in rows:
            if row['k'] == k and row['status'] == 'DONE':
                pairs.append(dict(tag=row['tag'], arm=row['arm'],
                                  old=row.pop('score_histogram_1967'), rejected=row.pop('score_histogram_rejected')))
        path = OUT / f'{prefix}{k}.json'
        with path.open('x') as target:
            target.write(json.dumps(pairs, separators=(',', ':')) + '\n')


def power(rows):
    output = []
    for k in KS:
        for arm in ARMS:
            done = [r for r in rows if (r['k'], r['arm'], r['status']) == (k, arm, 'DONE')]
            plants = [r for r in done if r['kind'] in CORPORA]
            checked = sum(r['checked'] for r in done)
            scan_cpu = sum(r['scan_cpu_seconds'] for r in done)
            if not plants:
                continue
            output.append(dict(k=k, arm=arm, checked=checked, scan_cpu_seconds=round(scan_cpu, 6),
                               cpu_seconds_per_schedule=scan_cpu / checked if checked else None,
                               median_survivors_1967=median(r['survivors_1967'] for r in plants),
                               median_survivors_kept=median(r['survivors_kept'] for r in plants),
                               median_prior_share_checked=median(r['prior_share_checked'] for r in plants),
                               median_prior_share_kept=median(r['prior_share_kept'] for r in plants),
                               median_guesses_1967={p: median(r['guesses_1967'][p] for r in plants) for p in ('50', '90')},
                               median_guesses_kept={p: median(r['guesses_kept'][p] for r in plants) for p in ('50', '90')}))
    return output


def pilot():
    protocol, commit = frozen()
    bounded()
    tick()
    receipt('STAGE2_START', status='START', preregistration_commit=commit, raw_eye_reads=0)
    cases = generate(protocol)
    sound = membership(cases, protocol)
    assert len(sound) == 108
    receipt('PRACTICE_REPLAY', status='PASSED', checks=sound, raw_eye_reads=0,
            packet_sha256=file_hash(PRACTICE.relative_to(ROOT)),
            historical_packet_sha256=protocol['practice']['replay_checksum'],
            key_roundtrip_bodies=sum(c['key_roundtrip_bodies'] for c in cases if c['kind'] in CORPORA),
            key_roundtrip_cells=sum(c['key_roundtrip_cells'] for c in cases if c['kind'] in CORPORA))
    with subprocess.Popen([sys.executable, '-B', __file__, 'worker1'], cwd=ROOT) as child:
        try:
            partial(0, cases, protocol, Checker(LIBRARY))
            while child.poll() is None:
                tick()
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    pass
            assert child.returncode == 0
        finally:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
    rows = [r for case in cases for r in read(GEN / f'pilot_{case["tag"]}.json')]
    comparisons = baseline_parity(rows)
    gate = gates(rows)
    pruning = all(r['status'] == 'DONE' for r in rows if r['kind'] in CORPORA) and any(g['pruning'] for g in gate)
    discrimination = any(g['discrimination'] for g in gate)
    cost = power(rows)
    write_histograms(rows, 'PILOT_HIST')
    receipt('STAGE2', status='SEALED', raw_eye_reads=0, prior_counts_replayed=comparisons, rows=rows,
            pruning_passed=pruning, discrimination_passed=discrimination, gates=gate,
            solve_cpu_seconds=round(sum(r['cpu_seconds'] for r in rows), 6))
    tick()
    receipt('STAGE3', status='POWER_AND_COST' if pruning else 'PILOT_CLOSEOUT_COST_SUMMARY',
            raw_eye_reads=0, rows=cost,
            stage4_status='AUTHORIZED' if pruning else 'CLOSED_BY_PRUNING_GATE')


def eye():
    protocol, commit = frozen()
    bounded()
    pilot_result = read(OUT / 'STAGE2.json')
    assert pilot_result['status'] == 'SEALED' and pilot_result['pruning_passed']
    assert disk_usage(ROOT).free >= 6 * 2**30
    assert not (OUT / 'EYE_ACCESS.json').exists()
    tick()
    receipt('STAGE4_START', status='BEFORE_SINGLE_READ', raw_eye_reads=0, preregistration_commit=commit)
    receipt('EYE_ACCESS', status='SINGLE_FROZEN_READ', path=EYE,
            stage2_sha256=file_hash((OUT / 'STAGE2.json').relative_to(ROOT)))
    payload = (ROOT / EYE).read_bytes()
    assert sha1(f'blob {len(payload)}\0'.encode() + payload).hexdigest() == protocol['eye']['frozen_blob']
    frame = setup(protocol)
    cipher = parse(payload, frame)
    audit(cipher, frame, False)
    glyphs = opening_labels(cipher)
    rows = sheet(dict(tag='Eye', glyphs=glyphs), protocol, Checker(LIBRARY),
                 process_time() + CAPS['eye_process_cpu_seconds'])
    for r in rows:
        g = next(g for g in pilot_result['gates'] if (g['k'], g['arm']) == (r['k'], r['arm']))
        r['verdict'] = ('UNKNOWN_CAP' if r['status'] != 'DONE' else
                        'EXCLUDED_LENGTH_RANGE' if not r['survivors_kept'] else
                        'EXPLORATORY_SUPPORT' if g['discrimination'] else 'PORTFOLIO_ONLY')
    write_histograms(rows, 'EYE_HIST')
    write(OUT / 'HANDOFF.json', dict(body_order=NAMES, canonical_openings=glyphs, top_n=LIMITS,
                                     prior=protocol['priors'], results=rows))
    receipt('STAGE4', status='DONE', raw_eye_reads=1, rows=rows)


def main():
    global start
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('freeze', 'amend', 'build', 'pilot', 'eye', 'worker1'))
    args = parser.parse_args()
    start = read(OUT / 'START.json')
    GEN.mkdir(exist_ok=True)
    os.environ.update(TMPDIR=str(GEN), XDG_CACHE_HOME=str(GEN), OPENBLAS_NUM_THREADS='1',
                      OMP_NUM_THREADS='1', VECLIB_MAXIMUM_THREADS='1')
    tick()
    actions = dict(freeze=freeze, amend=amend, build=build, pilot=pilot, eye=eye, worker1=lambda: worker(1))
    actions[args.stage]()


if __name__ == '__main__':
    main()
