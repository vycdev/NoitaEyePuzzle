"""Freeze, verify and run step 2082 on synthetic Noita puzzle sheets."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from fractions import Fraction
from hashlib import sha256
from importlib.metadata import version
from itertools import combinations
import json
import math
import os
from pathlib import Path
from random import Random
from shutil import disk_usage
from statistics import mean
import subprocess
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/sameclock_2082_20261129'
WORK = OUT / 'generated'
TEMP = WORK / 'tmp'
TEMP.mkdir(parents=True, exist_ok=True)
os.environ.update({name: str(TEMP) for name in ('TMPDIR', 'TMP', 'TEMP', 'XDG_CACHE_HOME')})
os.environ.update({name: '1' for name in (
    'OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
    'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS', 'RAYON_NUM_THREADS',
)})
sys.dont_write_bytecode = True

from sc2082k_counts import BANDS, OFFSETS, audit_basics, bitsets, copy_cells, literal, protected_ends, shuffle
from sc2082k_pilot import (
    ARMS, BOOKS, SIZES, decrypt, draw_source, encrypt, independent_sheet, key_args,
    keyed_sheet, layout, physical_encrypt, read_book, seed, source_parts, validate_sheet,
)


OLD = ROOT / 'results/tiesize_2034_20261128'
CURVE = ROOT / 'results/postdiv_1272_20261110/CURVE.csv'
WINDOWS = ROOT / 'results/windowimply_2013_20261128/FREEZE.json'
FIXSIZE = ROOT / 'results/fixsize_2041_20261128/STAGE0.json'
EYE_PATH = 'data/derived/trigrams.csv'
NAMES = ('E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5')
OWN = tuple(f'scripts/sc2082k_{name}.py' for name in ('counts', 'pilot', 'run'))
EYE_REPS = 200
RULES = {
    'K': 'Sum of literal equal-glyph comparisons at the same clock over all 36 pairs. '
         'Use t strictly greater than the first mismatching clock, and t <= 63.',
    'frame': 'Remove original cell 0. Body clock 0 is original cell 1.',
    'mask': 'For each band skip if either endpoint lies in any of the 18 repaired span legs.',
    'offsets': 'At signed delta compare A[t] to B[t+delta]. Both clocks must be strictly '
               'after the pair fork and inside their own bodies. All eligible clocks contribute. '
               'Peak is largest rate; report every tie and the raw-count maximum separately.',
    'null': 'Preserve each literal prefix through its last pairwise fork cell, body lengths and '
            'per-body glyph counts. Uniformly shuffle each remaining suffix and reject adjacent '
            'doubles including at the prefix boundary. Cap 20,000 draws per body.',
    'pilot_cutoff': 'Pooled independent-reset and suffix-shuffle K, empirical inverse-CDF '
                    '95th percentile. Need at least 18 of 20 strictly above it for EACH shared size.',
    'eye_verdict': 'K >= pilot cutoff is consistent. Otherwise K <= the Eye shuffles\' inverse-CDF '
                   '95th percentile is at shuffle level and counts against the tested shared-reset '
                   'behaviour. Otherwise unresolved.',
    'eye_percentiles': 'Midrank percentile and inclusive empirical counts. Also record plus-one '
                       'upper and lower tails; the lower resolution at N=20 is 1/21.',
    'bracket': 'Exploratory. Inclusive marginal linear 5th–95th percentile bands for each shared '
               'size. Joint descriptive inclusion requires all bands with comparisons inside their '
               'marginal intervals. Also report the separate K interval.',
    'links': 'Only on a consistent outcome. Publish equal glyph pairs at t <= 31 as candidates.',
}


def read(path):
    return json.loads(path.read_bytes())


def write(path, data, compact=False):
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = TEMP / f'{path.name}.writing'
    pending.write_text(json.dumps(data, indent=None if compact else 2, sort_keys=True,
                                  allow_nan=False) + '\n')
    pending.replace(path)


def stamp():
    start = read(OUT / 'START.json')
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_s=round(clock_gettime(CLOCK_UPTIME_RAW) - start['uptime_at_start'], 6),
                cpu_s=round(process_time(), 6))


def checkpoint(name, **payload):
    measure = stamp()
    write(OUT / f'{name}.json', dict(measure, **payload))
    print(name, payload.get('status', ''), measure, flush=True)


def start_stage(number):
    measure = stamp()
    caps = read(OUT / 'START.json')['stage_caps_s']
    anchor = measure['awake_s'] if number else 0
    deadline = min(7200, anchor + caps[number])

    def tick():
        elapsed = stamp()['awake_s']
        if elapsed >= deadline:
            raise TimeoutError(f'Stage {number} reached awake limit {deadline:.3f}s')

    tick()
    checkpoint(f'STAGE{number}_START', deadline_awake_s=deadline,
               free_bytes=disk_usage(ROOT).free)
    return tick


def pin(path):
    payload = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(payload), sha256=sha256(payload).hexdigest())


def verify(pins):
    for spec in pins:
        assert pin(ROOT / spec['path']) == spec, spec['path']


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True, timeout=30).strip()


def frozen_geometry():
    geometry = layout()
    repaired = read(WINDOWS)['layout']
    for key, val in geometry.items():
        assert repaired[key] == val
    fixed = read(FIXSIZE)['windows']
    assert geometry['windows'] == [[i, s, j, t, w['width']]
                                  for w in fixed for i, j in [w['bodies']] for s, t in [w['starts']]]
    assert len(geometry['opening_pairs']) == 36
    assert len(geometry['windows']) == 18
    return geometry


def archive_rebin(geometry):
    with CURVE.open(newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) > 63
    assert [int(row['d']) for row in rows] == list(range(len(rows)))
    assert sum(int(row['raw_agreements']) for row in rows) == 98
    assert sum(int(row['raw_opportunities']) for row in rows) == 3611
    profiles = [[0, 0] for _ in BANDS]
    for row in rows[1:]:
        d = int(row['d'])
        for fork in sorted({pair[2] for pair in geometry['opening_pairs']}):
            t = d + fork
            eligible = sum(f == fork and t < min(geometry['lengths'][i], geometry['lengths'][j])
                           for i, j, f in geometry['opening_pairs'])
            assert eligible == int(row[f'L{fork}_opportunities'])
            for k, (lo, hi) in enumerate(BANDS):
                if lo <= t and (hi is None or t < hi):
                    profiles[k][0] += int(row[f'L{fork}_agreements'])
                    profiles[k][1] += eligible
                    break
    return dict(K=sum(hits for hits, _ in profiles[:3]), bands=profiles)


def toy():
    plain = [[0, 1, 0, 1, 1, 0, 2, 0], [0, 0, 0, 0, 1, 1, 0, 2]]
    rows = [list(range(7)), list(range(7)), [1, 0, 2, 3, 4, 5, 6]]
    cipher = encrypt(plain, [3, 6, 1, 2, 0, 5, 4], rows, [0, 2, 4])
    untouched = [row[:6] for row in cipher]
    fork = [(0, 1, 1)]
    no_mask = [set(), set()]
    hits = [untouched[0][t] == untouched[1][t] for t in range(2, 6)]
    assert hits == [plain[0][t] == plain[1][t] for t in range(2, 6)]
    expected = [2, 4]
    assert literal(untouched, fork, no_mask) == bitsets(untouched, fork, no_mask)
    assert bitsets(untouched, fork, no_mask)['bands'][0] == expected
    return dict(matches_comparisons=expected, no_spaces_before_clock=6, card_count=7)


def stage0():
    tick = start_stage(0)
    geometry = frozen_geometry()
    masks = copy_cells(geometry['lengths'], geometry['windows'])
    old = read(OLD / 'CLOSEOUT.json')
    archived = {r['label']: {k: r[k] for k in ('path', 'sha256', 'bytes')}
                for r in old['retained'] if r['kind'] == 'sheet_with_key'}
    audit_labels = [f'pilot/{arm}/{lang}{index}'
                    for arm in ('SEP6', 'SEP11', 'SEP16', 'SEP24', 'FREE16')
                    for lang in ('en', 'fi') for index in (1, 2)]
    assert len(audit_labels) == 20
    books = {lang: [dict(id=i, title=title,
                        raw=pin(ROOT / f'generated/noadj_1775/sources/pg{i}.txt')) for i, title in entries]
             for lang, entries in BOOKS.items()}
    geometry_pins = [pin(p) for p in (WINDOWS, FIXSIZE, CURVE, OLD / 'CLOSEOUT.json',
                    ROOT / 'results/windowlegal_2011_20261128/EYE_LAYOUT.json',
                    ROOT / 'results/schedprice_2027_20261128/TIES.json')]
    script_dir = ROOT / 'scripts'
    dependencies = {Path(m.__file__).resolve() for m in list(sys.modules.values())
                    if getattr(m, '__file__', None) and Path(m.__file__).resolve().parent == script_dir}
    dependencies.add(script_dir / 'eg1279_generator.py')
    checkpoint('PROTOCOL', status='FROZEN_BEFORE_PILOT_AND_EYE', rules=RULES, bands=BANDS,
               offsets=OFFSETS, geometry=geometry, mask_cells=sum(map(len, masks)),
               geometry_pins=geometry_pins, source_pins=[pin(p) for p in sorted(dependencies)],
               held_out_books=books, book_slice='middle half after Gutenberg normalization',
               historical_sheets=[archived[label] for label in audit_labels],
               python=sys.version, python_sat=version('python-sat'), workers=1, eye_shuffles=EYE_REPS,
               seed_scheme='SHA-256 prefix sc2082k-v1; fixed language, index, arm and draw labels',
               source_draw='Step 2034/2011 fork-and-copy projection, 27 tokens and 12-letter cap. '
                           'Five draws per book. Same 20 sources in each arm.',
               key_draw='Step 2034 no-adjacent reader bank, unit advance, derangements conditioned '
                        'on universal zero adjacent doubles.',
               control_parent='Per donor, use one of sizes 8/12/16 in a fixed cycle with 7/6/7 counts. '
                              'Independent deck only varies reset assignments outside the fixed prefix/fork emissions. '
                              'The shuffle permutes suffix positions and need not retain copy windows.')
    frozen = read(OUT / 'PROTOCOL.json')
    verify(frozen['historical_sheets'])
    check = toy()
    for label in audit_labels:
        tick()
        sheet = read(ROOT / archived[label]['path'])
        cipher = sheet['ciphertext']
        audit_basics(cipher, geometry['lengths'], geometry['opening_pairs'])
        assert literal(cipher, geometry['opening_pairs'], masks) == bitsets(
            cipher, geometry['opening_pairs'], masks)
    archived_control = read(ROOT / archived['pilot/SEP16/en1']['path'])
    q, moves, readers = key_args(archived_control['known_key'])
    clear = decrypt(archived_control['ciphertext'], q, moves, readers)
    assert clear == archived_control['plaintext']
    assert encrypt(clear, q, moves, readers) == archived_control['ciphertext']
    assert physical_encrypt(readers, q, moves, clear) == archived_control['ciphertext']
    tick()
    checkpoint('STAGE0', status='PASS', eye_reads=0, score_cross_checks=len(audit_labels),
               verified_bodies=len(clear), verified_symbols=sum(map(len, clear)), toy=check,
               ledger=dict(disposition='prior Eye aggregate reconstructible; no exact family-matched run',
                           files=['notes/IDEAS.md', 'data/research-map.json', 'research-map.html',
                                  'notes/EYE_FACTS.md', 'notes/*.md'],
                           nearby_steps=[1183, 1272, 1306, 1308, 1782, 1848, 1850, 1961, 1963, 1988, 1996, 2041],
                           rebin=archive_rebin(geometry),
                           explanation='1272 published all-pair counts by fork depth and relative distance; '
                                       'the comparable family calibration in 1988 has shorter masked bands. '
                                       '1996 uses a masked vector of fork-relative and lag-83 counts. '
                                       'No matching cutoff, platform or control design for K found.'))


def inverse_cdf(values, p):
    return sorted(values)[math.ceil(len(values) * p) - 1]


def linear_quantile(values, p):
    values = sorted(values)
    idx = (len(values) - 1) * p
    lo, hi = math.floor(idx), math.ceil(idx)
    return round(values[lo] + (idx - lo) * (values[hi] - values[lo]), 6)


def auc(a, b):
    return (sum(x > y for x in a for y in b) + .5 * sum(x == y for x in a for y in b)) / (len(a)*len(b))


def interval(values):
    return [linear_quantile(values, .05), linear_quantile(values, .95)]


def band_values(rows, field, k):
    return [row['profile'][field][k][0] for row in rows]


def pilot():
    tick = start_stage(1)
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    frozen = read(OUT / 'PROTOCOL.json')
    verify(frozen['geometry_pins'] + frozen['source_pins'])
    geometry = frozen['geometry']
    forks = geometry['opening_pairs']
    masks = copy_cells(geometry['lengths'], geometry['windows'])
    ends = protected_ends(geometry['lengths'], forks)
    sources = frozen['held_out_books']
    book_rows = {lang: [(spec['id'], read_book(ROOT / spec['raw']['path'])) for spec in pairs]
                 for lang, pairs in sources.items()}
    verify([entry['raw'] for pairs in sources.values() for entry in pairs])
    parts = source_parts(geometry)
    scores = []
    for lang, books in book_rows.items():
        for index in range(10):
            tick()
            book, corpus = books[index % len(books)]
            label = f'pilot/{lang}{index+1:02d}'
            plain, donor = draw_source(geometry, corpus, f'sc2082k-v1/{label}', parts)
            plants = {arm: keyed_sheet(geometry, plain, arm, f'{label}/{arm}', tick)
                      for arm in ('SEP8', 'SEP12', 'SEP16', 'FREE16')}
            # Over the two languages the fixed cycle chooses each parent 7, 6 and 7 times.
            parent_size = SIZES[(index + (2 if lang == 'fi' else 0)) % len(SIZES)]
            parent = plants[f'SEP{parent_size}']
            independent = independent_sheet(geometry, parent, plain, ends,
                                            Random(seed(f'{label}/INDEPENDENT')))
            assert len(validate_sheet(geometry, independent['ciphertext'])) == 18
            shuffled, retries = shuffle(parent['ciphertext'], ends, Random(seed(f'{label}/SHUFFLE')), tick)
            arms = {**plants, 'INDEPENDENT': independent,
                    'SHUFFLE': dict(ciphertext=shuffled, suffix_attempts=retries)}
            case_path = WORK / 'sheets' / f'{lang}{index+1:02d}.json'
            write(case_path, dict(label=label, book=book, source=donor, plaintext=plain,
                                  controls_parent_size=parent_size, arms=arms), compact=True)
            for arm in ARMS:
                cipher = arms[arm]['ciphertext']
                audit_basics(cipher, geometry['lengths'], forks)
                prof = bitsets(cipher, forks, masks, offsets=False)
                assert prof == literal(cipher, forks, masks, offsets=False)
                scores.append(dict(label=label, arm=arm, language=lang, book=book,
                                   control_parent_size=parent_size, file=pin(case_path), profile=prof))
    write(OUT / 'PILOT_SHEETS.json', scores, compact=True)
    grouped = {arm: [row for row in scores if row['arm'] == arm] for arm in ARMS}
    ks = {arm: [row['profile']['K'] for row in rows] for arm, rows in grouped.items()}
    assert all(len(values) == 20 for values in ks.values())
    assert Counter(row['control_parent_size'] for row in grouped['SHUFFLE']) == {8: 7, 12: 6, 16: 7}
    cutoff = inverse_cdf(ks['INDEPENDENT'] + ks['SHUFFLE'], .95)
    fields = ('bands', 'masked_bands')
    summary = {arm: dict(K_mean=mean(values), K_range=[min(values), max(values)],
                         K_central90=interval(values), K_gt_cutoff=sum(k > cutoff for k in values),
                         K_ge_cutoff=sum(k >= cutoff for k in values),
                         by_language={lang: sum(r['profile']['K'] > cutoff for r in grouped[arm]
                                               if r['language'] == lang) for lang in BOOKS},
                         **{field: [dict(mean=mean(band_values(grouped[arm], field, k)),
                                         central90=interval(band_values(grouped[arm], field, k)),
                                         comparisons=grouped[arm][0]['profile'][field][k][1])
                                    for k in range(len(BANDS))] for field in fields})
               for arm, values in ks.items()}
    aucs = {f'{a} vs {b}': {field: [auc(band_values(grouped[a], field, k),
                                        band_values(grouped[b], field, k))
                                    if summary[a][field][k]['comparisons'] else None
                                    for k in range(len(BANDS))] for field in fields}
            for a, b in combinations(('SEP8', 'SEP12', 'SEP16'), 2)}
    passed = all(summary[f'SEP{size}']['K_gt_cutoff'] >= 18 for size in SIZES)
    tick()
    checkpoint('STAGE1', status='PASS' if passed else 'UNPOWERED', K_cutoff=cutoff,
               arms=summary, auc_first_larger=aucs,
               silent_book_controls='Synthetic labels and known-key replay only. No plaintext search.',
               pilot_manifest=pin(OUT / 'PILOT_SHEETS.json'), eye_reads=0)


def eye_freeze():
    pilot = read(OUT / 'STAGE1.json')
    assert pilot['status'] == 'PASS'
    frozen = read(OUT / 'PROTOCOL.json')
    verify(frozen['geometry_pins'] + frozen['source_pins'] + [pilot['pilot_manifest']])
    checkpoint('EYE_FREEZE', status='FROZEN_BEFORE_EYE_ACCESS',
               code=[pin(ROOT / name) for name in OWN], protocol=pin(OUT / 'PROTOCOL.json'),
               pilot=pin(OUT / 'STAGE1.json'), K_cutoff=pilot['K_cutoff'], rules=RULES,
               eye_path=EYE_PATH, shuffle_draws=EYE_REPS, eye_reads=0)


def parse_eye(payload, lengths):
    groups = {name: {} for name in ('east1', 'west1', 'east2', 'west2', 'east3',
                                    'west3', 'east4', 'west4', 'east5')}
    for row in csv.DictReader(payload.decode().splitlines()):
        body = groups[row['message']]
        i, glyph = int(row['index']), int(row['value'])
        assert i not in body and int(row['digits_base5'], 5) == glyph
        body[i] = glyph
    assert all(set(row) == set(range(n+1)) for row, n in zip(groups.values(), lengths, strict=True))
    return [[row[t] for t in range(1, n+1)] for row, n in zip(groups.values(), lengths, strict=True)]


def placement(reference, observed):
    n = len(reference)
    lt = sum(x < observed for x in reference)
    eq = reference.count(observed)
    return dict(n=n, lt=lt, eq=eq, le=lt+eq, ge=n-lt, midrank_percentile=100*(lt+eq/2)/n,
                lower_plus_one=(lt+eq+1)/(n+1), upper_plus_one=(n-lt+1)/(n+1))


def peaks(scan):
    best_rate = max(Fraction(hits, n) for _, hits, n in scan if n)
    most = max(hits for _, hits, _ in scan)
    return dict(rate=[row for row in scan if row[2] and Fraction(row[1], row[2]) == best_rate],
                count=[row for row in scan if row[1] == most])


def eye():
    tick = start_stage(2)
    frozen = read(OUT / 'EYE_FREEZE.json')
    frozen_paths = [*frozen['code'], frozen['protocol'], frozen['pilot']]
    verify(frozen_paths)
    head = git('rev-parse', 'HEAD')
    for spec in frozen_paths + [pin(OUT / 'EYE_FREEZE.json')]:
        name = spec['path']
        assert git('rev-parse', f'{head}:{name}') == git('hash-object', name)
    pilot_data = read(OUT / 'STAGE1.json')
    assert pilot_data['status'] == 'PASS' and pilot_data['K_cutoff'] == frozen['K_cutoff']
    protocol = read(OUT / 'PROTOCOL.json')
    verify(protocol['source_pins'] + protocol['geometry_pins'] + [pilot_data['pilot_manifest']])
    rows = read(OUT / 'PILOT_SHEETS.json')
    geometry = protocol['geometry']
    lengths, forks = geometry['lengths'], geometry['opening_pairs']
    masks = copy_cells(lengths, geometry['windows'])
    ends = protected_ends(lengths, forks)
    tick()
    checkpoint('EYE_ACCESS', status='SINGLE_FROZEN_READ', path=frozen['eye_path'], freeze_commit=head)
    payload = (ROOT / frozen['eye_path']).read_bytes()
    bodies = parse_eye(payload, lengths)
    audit_basics(bodies, lengths, forks)
    observed = bitsets(bodies, forks, masks)
    assert observed == literal(bodies, forks, masks)
    archived = read(OUT / 'STAGE0.json')['ledger']['rebin']
    assert {key: observed[key] for key in ('K', 'bands')} == archived
    null_rows = []
    for index in range(EYE_REPS):
        tick()
        random_seed = seed(f'eye/shuffle/{index+1:03d}')
        control, retries = shuffle(bodies, ends, Random(random_seed), tick)
        audit_basics(control, lengths, forks)
        assert all(trial[:end] == parent[:end] for trial, parent, end in zip(control, bodies, ends))
        out = bitsets(control, forks, masks)
        null_rows.append(dict(index=index+1, seed=random_seed, attempts=retries, profile=out))
    null_path = OUT / 'EYE_SHUFFLES.json'
    write(null_path, null_rows, compact=True)
    null_ks = [row['profile']['K'] for row in null_rows]
    k = observed['K']
    null_cutoff = inverse_cdf(null_ks, .95)
    if k >= frozen['K_cutoff']:
        verdict = 'CONSISTENT'
    elif k <= null_cutoff:
        verdict = 'AT_SHUFFLE_LEVEL'
    else:
        verdict = 'UNRESOLVED'
    comparisons = {}
    for arm in (*(f'SEP{size}' for size in SIZES), 'FREE16', 'INDEPENDENT', 'SHUFFLE'):
        reference = [r['profile']['K'] for r in rows if r['arm'] == arm]
        summary = dict(K_placement=placement(reference, k), K_central90=interval(reference))
        if arm.startswith('SEP'):
            for field in ('bands', 'masked_bands'):
                ranges = [b['central90'] for b in pilot_data['arms'][arm][field]]
                inside = [lo <= hits <= hi if n else None
                          for (lo, hi), (hits, n) in zip(ranges, observed[field], strict=True)]
                summary[field] = dict(intervals=ranges, inside=inside,
                                      all_eligible_inside=all(x is not False for x in inside))
        comparisons[arm] = summary
    if verdict == 'CONSISTENT':
        links = [dict(a=NAMES[i], b=NAMES[j], clock=t, glyph=bodies[i][t],
                      either_in_repaired_span=t in masks[i] or t in masks[j])
                 for i, j, fork in forks for t in range(fork+1, 32) if bodies[i][t] == bodies[j][t]]
        assert len(links) == sum(h for h, _ in observed['bands'][:2])
        write(OUT / 'CANDIDATE_LINKS.json', dict(status='EXPLORATORY', links=links))
    else:
        links = []
    tick()
    checkpoint('STAGE2', status=verdict, profile=observed, K_cutoff=frozen['K_cutoff'],
               eye_shuffle_K=dict(cutoff=null_cutoff, range=[min(null_ks), max(null_ks)],
                                  mean=mean(null_ks), placement=placement(null_ks, k)),
               placements=comparisons, offset_peaks=peaks(observed['offset_scan']),
               candidate_link_count=len(links), eye_reads=1, input_sha256=sha256(payload).hexdigest(),
               freeze_commit=head, shuffles=pin(null_path))


def closeout_start():
    start_stage(3)


def closeout():
    measure = stamp()
    assert measure['awake_s'] < read(OUT / 'STAGE3_START.json')['deadline_awake_s']
    retained = [pin(path) for path in sorted((WORK / 'sheets').glob('*.json'))]
    stage1 = read(OUT / 'STAGE1.json')
    stage2 = OUT / 'STAGE2.json'
    stage0 = read(OUT / 'STAGE0.json')
    if not stage2.is_file():
        assert stage1['status'] == 'UNPOWERED' and not (OUT / 'EYE_ACCESS.json').exists()
        checkpoint('STAGE2', status='GATED_UNPOWERED', eye_reads=0, eye_shuffles=0,
                   archived_only=stage0['ledger']['rebin'])
    result = read(stage2)
    tracked_cpu = {str(i): read(OUT / f'STAGE{i}.json')['cpu_s'] for i in (0, 1, 2)}
    checkpoint('STAGE3', status='READY_TO_COMMIT', eye_reads=result['eye_reads'],
               readable_text=False, research_cpu_s=sum(tracked_cpu.values()), stage_cpu_s=tracked_cpu,
               retained_synthetic_donors=len(retained), retained_generated_bytes=sum(r['bytes'] for r in retained),
               retained_files=retained, scratch_over_1_GiB=False,
               eye_shuffle_receipt=result.get('shuffles'), recovery_gate_credit=False,
               protected_files='IDEAS, README, AGENTS, and both research maps')


def main():
    commands = dict(stage0=stage0, pilot=pilot, freeze=eye_freeze, eye=eye,
                    closeout_start=closeout_start, closeout=closeout)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=commands)
    commands[parser.parse_args().command]()


if __name__ == '__main__':
    main()
