"""Freeze, calibrate and conditionally read the step 2083 Noita statistic."""

import argparse
from collections import Counter
import csv
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
from itertools import product
import json
from math import ceil, floor
import os
from pathlib import Path
from random import Random
from shutil import disk_usage
from statistics import mean
import subprocess
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/forkdepth_2083_20261129'
WORK = OUT / 'generated'
TEMP = WORK / 'tmp'
TEMP.mkdir(parents=True, exist_ok=True)
os.environ.update(dict.fromkeys(('TMPDIR', 'TMP', 'TEMP', 'XDG_CACHE_HOME'), str(TEMP)))
os.environ.update(dict.fromkeys(('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                                'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'), '1'))
sys.dont_write_bytecode = True

from fd2083_counts import DEPTHS, EARLY, LATE, WINDOWS, bitsets, literal, reduce_pairs, scores
from fd2083_practice import ALPHABET, ARMS, LANGUAGES, MODELS, SEPARATORS, Sources, book_tokens, packets, seed
from sc2082k_counts import audit_basics, protected_ends, shuffle
from tz2034_model import layout


ARCHIVE = 'results/postdiv_1272_20261110/EYE.json'
CURVE = 'results/postdiv_1272_20261110/CURVE.csv'
STEP2082 = 'results/sameclock_2082_20261129/PROTOCOL.json'
GEOMETRY = ('results/windowlegal_2011_20261128/EYE_LAYOUT.json',
            'results/schedprice_2027_20261128/TIES.json')
EYE_PATH = 'data/derived/trigrams.csv'
OWN = tuple(f'scripts/fd2083_{name}.py' for name in ('counts', 'practice', 'run'))
BOOKS = {
    'audit': {'en': (1400,), 'fi': (65928,)},
    'pilot': {'en': (79525, 79731), 'fi': (79898, 79956)},
    'reference': {'en': (1260,), 'fi': (71242,)},
}
N_DRAWS = {'pilot': 40, 'reference': 200}
EYE_SHUFFLES = 200
THRESHOLDS = {'FREE16': .90, 'SPARSE-4': .90, 'INDEPENDENT': .85}
RULES = {
    'frame': 'Remove original glyph 0. Body clock 0 is original glyph 1, as in step 2082.',
    'window': 'For each of the 36 pairwise forks at d, compare equal-clock glyphs at d+1 through d+H, '
              'inclusive, within both bodies. Do not mask copies or deduplicate pairs.',
    'primary': 'For H16, E sums counts at depths 2, 5 and 9. L sums depths 20 and 24.',
    'report_only': 'Per-depth hit/opportunity counts at H8, H16 and H32, and E/L at all three widths.',
    'pilot': 'Pool 20 EN and 20 FI per arm per text model. Score E with larger Separator as positive. '
             'AUC gives half credit to ties. Require every threshold under P for each Separator size.',
    'reference': 'Pool 100 EN and 100 FI new draws per arm and text model, on books absent from '
                 'audit and pilot. Use linear empirical 5th and 95th percentiles and inclusive bounds.',
    'placement': 'Report marginal midrank percentiles and inclusive plus-one tails. The joint central '
                 '90% region uses the empirical inverse-CDF 90th percentile of the maximum absolute '
                 'marginal midrank displacement from 50, with boundary ties included. Also report '
                 'inclusion in both marginal central 90% intervals.',
    'against_separator': 'Eye E strictly below every Separator E 5th percentile under both P and T.',
    'inside_separator': 'If Eye E lies in any Separator central 90% interval under P, then no '
                        'contradiction and the 2082 band replay gives a definition artefact.',
    'otherwise': 'Unresolved.',
    'eye': 'One EXPLORATORY fresh count, only after a passing pilot and committed reference freeze. '
           'Rule selected after published Eye counts. 200 position shuffles; no key fit.',
}


def read(file):
    return json.loads(file.read_bytes())


def pin(path):
    payload = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), bytes=len(payload), sha256=sha256(payload).hexdigest())


def verify(pins):
    for spec in pins:
        assert pin(ROOT / spec['path']) == spec, spec['path']


def write(file, data):
    assert not file.exists(), file
    pending = TEMP / f'{file.name}.pending'
    pending.write_text(json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + '\n')
    pending.replace(file)


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW)


def stamp():
    start = read(OUT / 'START.json')
    age = awake() - start['start_awake']
    if age >= start['hard_awake_seconds']:
        raise TimeoutError('Step 2083 hard limit reached')
    return dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(age, 6),
                free_bytes=disk_usage(ROOT).free)


def checkpoint(name, status, **data):
    row = dict(stamp(), status=status, **data)
    write(OUT / f'{name}.json', row)
    print(name, status, f"{row['awake_seconds']:.3f}s awake", flush=True)


def stage_clock(stage):
    cpu_start = process_time()
    start = read(OUT / 'START.json')
    clock_file = OUT / f'STAGE{stage}_START.json'
    if not clock_file.exists():
        checkpoint(f'STAGE{stage}_START', 'RUNNING')
    limit = min(start['hard_awake_seconds'],
                read(clock_file)['awake_seconds'] + start['stage_caps_seconds'][stage])

    def tick():
        if awake() - start['start_awake'] >= limit:
            raise TimeoutError(f'Stage {stage} awake limit reached')

    tick()
    return tick, cpu_start


def archive_replay(sizes, forks):
    """Recompute 1272's definition solely from its stored agreement coordinates."""
    receipt = read(ROOT / ARCHIVE)
    assert [(row['i'], row['j'], row['L']) for row in receipt['pairs']] == list(map(tuple, forks))
    pairs = []
    for row in receipt['pairs']:
        i, j, d = (row[field] for field in ('i', 'j', 'L'))
        positions = row['equal_positions']
        stop = min(sizes[i], sizes[j])
        assert positions == [d + lag for lag, flag in enumerate(row['curve']) if flag]
        assert len(row['curve']) == stop - d and d not in positions
        pairs.append((d, stop, sum(1 << clock for clock in positions)))
    reconstructed = reduce_pairs(pairs, first=0)
    with (ROOT / CURVE).open(newline='') as f:
        curve = list(csv.DictReader(f))
    assert [int(row['d']) for row in curve] == list(range(len(curve)))
    for h, groups in reconstructed.items():
        for d, (hits, cells) in groups.items():
            assert receipt['groups'][str(d)][str(h)] == dict(agreements=hits, opportunities=cells)
            assert [hits, cells] == [sum(int(row[f'L{d}_{field}']) for row in curve[:h])
                                     for field in ('agreements', 'opportunities')]
    return reconstructed


def book_path(phase, book_id):
    folder = 'noadj_1775' if phase == 'pilot' else 'eyelike_1774'
    return ROOT / f'generated/{folder}/sources/pg{book_id}.txt'


def load_books(specs, phase):
    corpora = {}
    for lang, rows in specs[phase].items():
        corpora[lang] = []
        for book in rows:
            spec = book['pin']
            payload = (ROOT / spec['path']).read_bytes()
            assert len(payload) == spec['bytes'] and sha256(payload).hexdigest() == spec['sha256']
            tokens = book_tokens(payload.decode('utf-8-sig'))
            assert len(tokens) == book['tokens'] and sha256(bytes(tokens)).hexdigest() == book['token_sha256']
            corpora[lang].append((book['id'], tokens))
    return corpora


def protocol():
    geometry = layout()
    previous = read(ROOT / STEP2082)
    assert geometry == previous['geometry'] and len(geometry['opening_pairs']) == 36
    assert len(geometry['windows']) == 18
    current_2082_count = pin(ROOT / 'scripts/sc2082k_counts.py')
    assert current_2082_count in previous['source_pins']
    book_specs = {}
    for phase, langs in BOOKS.items():
        book_specs[phase] = {}
        for lang, ids in langs.items():
            specs = []
            for book_id in ids:
                path = book_path(phase, book_id)
                tokens = book_tokens(path.read_text(encoding='utf-8-sig'))
                assert len(tokens) > 5000
                specs.append(dict(id=book_id, pin=pin(path), tokens=len(tokens),
                                  token_sha256=sha256(bytes(tokens)).hexdigest(),
                                  token_27_frequency=tokens.count(27)))
            book_specs[phase][lang] = specs
    # All repository dependencies currently imported come from task code or named
    # practice modules. The source replayer itself does not inspect archive answers.
    script_dir = ROOT / 'scripts'
    dependencies = {Path(m.__file__).resolve() for m in tuple(sys.modules.values())
                    if getattr(m, '__file__', None) and Path(m.__file__).resolve().parent == script_dir}
    dependencies.update(ROOT / name for name in OWN)
    checkpoint('PROTOCOL', 'FROZEN_BEFORE_ANY_SHEETS', rules=RULES, geometry=geometry,
               geometry_pins=[pin(ROOT / name) for name in (*GEOMETRY, STEP2082, ARCHIVE, CURVE)],
               code_pins=[pin(path) for path in sorted(dependencies)], books=book_specs,
               python=sys.version, python_sat=version('python-sat'), arms=ARMS, models=MODELS,
               early_depths=EARLY, late_depths=LATE, windows=WINDOWS, thresholds=THRESHOLDS,
               draws_per_arm_model=N_DRAWS, eye_shuffles=EYE_SHUFFLES, alphabet=ALPHABET,
               seeds='SHA-256 first 128 bits; namespace fd2083-v1/PHASE/MODEL/LANG/INDEX',
               text='Step 1272 P or T before step 2034 copy/fork and word-bound projection. '
                    'Crop middle half of each Gutenberg body. Fold accents except ä. '
                    'T changes each eligible non-leading child token with probability 1/8, '
                    'uniformly to another token before projection and forced fork edits.',
               keys='A common random 83-card reset and 28 cyclically separated random readers. '
                    'Emit, advance +1, then apply the fixed token permutation. Conditioning '
                    'each row on universal zero adjacent doubles. W4 retains rank zero identity.',
               controls='Matched donor controls cycle the Separator sizes per language. Independent '
                        'uniform reset permutations retain only the tree equalities/inequalities, '
                        'with shared readers and moves. Position shuffles fix each prefix through '
                        'its last fork, per-body counts, lengths and zero doubles; copies are free.',
               aim='Unexamined prediction: binding P-model separation on the E statistic, then '
                   'one H16 (d+1 through d+16) E/L placement against frozen references. Historical '
                   'all-nine tree, repaired copy geometry and mismatch-inclusive totals were used.')


def stage0():
    tick, cpu_start = stage_clock(0)
    protocol()
    pre = read(OUT / 'PROTOCOL.json')
    geometry = pre['geometry']
    forks = geometry['opening_pairs']
    legacy = archive_replay(geometry['lengths'], forks)
    assert list(legacy[16].values()) == [[3, 288], [6, 144], [3, 48], [9, 48], [8, 48]]
    # Verify the boundary on synthetic equality masks with a hit only at d+16.
    assert reduce_pairs([(2, 22, 1 << 18)])[16][2] == [1, 16]
    assert reduce_pairs([(2, 22, 1 << 18)], first=0)[16][2] == [0, 16]
    audit = load_books(pre['books'], 'audit')
    sources = Sources(geometry)
    checks = []
    for index in range(20):
        tick()
        lang = LANGUAGES[index % 2]
        model = MODELS[(index // 2) % 2]
        arm = ARMS[index % len(ARMS)]
        label = f'audit/{model}/{lang}/{index}'
        book, corpus = audit[lang][0]
        plain, _ = sources.draw(corpus, label, model)
        (_, glyphs, rejected), = packets(geometry, plain, label, index, tick, (arm,))
        profile = bitsets(glyphs, forks)
        assert profile == literal(glyphs, forks)
        checks.append(dict(label=label, arm=arm, book=book, score=scores(profile), rejected=rejected,
                           synthetic_sha256=sha256(b''.join(map(bytes, glyphs))).hexdigest(),
                           exact_roundtrip=arm != 'SHUFFLE', zero_doubles=True))
    tick()
    checkpoint('STAGE0', 'PASS', ledger='No exact earlier fork-depth split with the required control suite',
               nearby=[1183, 1272, 1306, 1308, 1848, 1850, 1961, 1963, 1988, 1996, 2082],
               historical_scope='EXPLORATORY publication replay only; no glyphs accessed',
               archived_mismatch_inclusive=legacy,
               definition_difference='The forced mismatch (always zero) is omitted and d+H is added. '
                                     'Like 2082, the first eligible comparison is d+1.',
               audit=checks, counter_agreement=len(checks), raw_eye_reads=0,
               cpu_seconds=process_time() - cpu_start)


def interval(values):
    ordered = sorted(values)
    result = []
    for p in (.05, .95):
        h = (len(ordered) - 1) * p
        low = floor(h)
        result.append(round(ordered[low] + (h - low) * (ordered[ceil(h)] - ordered[low]), 9))
    return result


def distribution(values):
    ordered = sorted(values)
    n = len(ordered)
    median = (ordered[(n - 1) // 2] + ordered[n // 2]) / 2
    return dict(n=n, mean=mean(ordered), median=median, central90=interval(ordered),
                range=[ordered[0], ordered[-1]], counts=dict(sorted(Counter(ordered).items())))


def auc(first, second):
    return sum((a > b) + .5 * (a == b) for a in first for b in second) / (len(first) * len(second))


def measure(phase, stage):
    tick, cpu_start = stage_clock(stage)
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    if phase == 'reference':
        pilot = read(OUT / 'STAGE1.json')
        assert pilot['status'] == 'PASS'
        verify(pilot['manifests'])
    pre = read(OUT / 'PROTOCOL.json')
    verify(pre['code_pins'] + pre['geometry_pins'])
    geometry = pre['geometry']
    forks = geometry['opening_pairs']
    src = Sources(geometry)
    books = load_books(pre['books'], phase)
    n = N_DRAWS[phase]
    values, manifests, source_hashes = {}, [], set()
    profile_fields = [f'H{h}_D{d}' for h, d in product(WINDOWS, DEPTHS)]
    for model in MODELS:
        values[model] = {arm: [] for arm in ARMS}
        name = f'{phase.upper()}_SHEETS_{model}.csv'
        pending, manifest = TEMP / f'{name}.pending', OUT / name
        assert not manifest.exists()
        with pending.open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['model', 'language', 'index', 'arm', 'book',
                                    'offsets', 'text_edits', 'space_edits', 'source_sha256',
                                    'synthetic_sha256', 'rejections', 'glyphs', *profile_fields, 'E', 'L'])
            writer.writeheader()
            for lang in LANGUAGES:
                for index in range(n // 2):
                    tick()
                    book, corpus = books[lang][index % len(books[lang])]
                    label = f'{phase}/{model}/{lang}/{index}'
                    plain, info = src.draw(corpus, label, model)
                    source_hash = sha256(b''.join(map(bytes, plain))).hexdigest()
                    assert source_hash not in source_hashes
                    source_hashes.add(source_hash)
                    for arm, glyphs, rejected in packets(geometry, plain, label, index, tick):
                        profile = bitsets(glyphs, forks)
                        E, L = scores(profile)
                        values[model][arm].append((E, L))
                        writer.writerow(dict(model=model, language=lang, index=index, arm=arm, book=book,
                                        **info, source_sha256=source_hash,
                                        synthetic_sha256=sha256(b''.join(map(bytes, glyphs))).hexdigest(),
                                        rejections=rejected, glyphs=len(set().union(*glyphs)), E=E, L=L,
                                        **{f'H{h}_D{d}': profile[h][d][0] for h, d in product(WINDOWS, DEPTHS)}))
        pending.replace(manifest)
        manifests.append(pin(manifest))
    assert all(len(rows) == n for group in values.values() for rows in group.values())
    summaries = {model: {
        arm: {name: distribution([row[index] for row in rows]) for index, name in enumerate(('E', 'L'))}
        for arm, rows in group.items()} for model, group in values.items()}
    details = dict(summaries=summaries, manifests=manifests, source_donors=len(source_hashes),
                   sheets=len(source_hashes) * len(ARMS), raw_eye_reads=0)
    if phase == 'pilot':
        def early(model, arm):
            return [E for E, _ in values[model][arm]]

        aucs = {model: {sep: {arm: auc(early(model, sep), early(model, arm)) for arm in THRESHOLDS}
                        for sep in SEPARATORS} for model in MODELS}
        passing = {sep: {arm: aucs['P'][sep][arm] >= threshold for arm, threshold in THRESHOLDS.items()}
                   for sep in SEPARATORS}
        between = {model: dict(
            mean_order=summaries[model]['SEP16']['E']['mean'] > summaries[model]['SPARSE-2']['E']['mean']
                > summaries[model]['FREE16']['E']['mean'],
            auc_sep16_over_sparse2=auc(early(model, 'SEP16'), early(model, 'SPARSE-2')),
            auc_sparse2_over_free16=auc(early(model, 'SPARSE-2'), early(model, 'FREE16')))
            for model in MODELS}
        passed = all(all(row.values()) for row in passing.values())
        details.update(pilot_auc=aucs, passing=passing, sparse2_between=between)
        status = 'PASS' if passed else 'UNPOWERED'
    else:
        details.update(protocol=pin(OUT / 'PROTOCOL.json'), pilot=pin(OUT / 'STAGE1.json'),
                       eye_path=EYE_PATH, rules=RULES, code=[pin(ROOT / path) for path in OWN])
        status = 'FROZEN_BEFORE_EYE_ACCESS'
    tick()
    checkpoint(f'STAGE{stage}', status, **details, cpu_seconds=process_time() - cpu_start)


def parse_eye(payload, lengths):
    groups = {name: {} for name in ('east1', 'west1', 'east2', 'west2', 'east3',
                                    'west3', 'east4', 'west4', 'east5')}
    for row in csv.DictReader(payload.decode().splitlines()):
        body = groups[row['message']]
        clock, glyph = int(row['index']), int(row['value'])
        assert clock not in body and int(row['digits_base5'], 5) == glyph
        body[clock] = glyph
    assert all(set(row) == set(range(n + 1)) for row, n in zip(groups.values(), lengths, strict=True))
    return [[row[t] for t in range(1, n + 1)] for row, n in zip(groups.values(), lengths, strict=True)]


def placement(values, observed):
    n = len(values)
    lt = sum(value < observed for value in values)
    eq = values.count(observed)
    lo, hi = interval(values)
    return dict(n=n, lt=lt, eq=eq, percentile=100 * (lt + eq / 2) / n,
                lower_plus_one=(lt + eq + 1) / (n + 1), upper_plus_one=(n - lt + 1) / (n + 1),
                central90=[lo, hi], inside=lo <= observed <= hi)


def joint_placement(rows, observed):
    marginals = list(map(list, zip(*rows, strict=True)))
    # On this small discrete grid, precompute the exact marginal midranks.
    ranks = [{x: placement(values, x)['percentile'] for x in set(values + [y])}
             for values, y in zip(marginals, observed, strict=True)]

    def distance(row):
        return max(abs(rank[x] - 50) for rank, x in zip(ranks, row, strict=True))

    distances = sorted(map(distance, rows))
    observed_distance = distance(observed)
    cutoff = distances[ceil(.9 * len(rows)) - 1]
    E, L = [placement(values, x) for values, x in zip(marginals, observed, strict=True)]
    return dict(E=E, L=L, inside_both_marginal90=E['inside'] and L['inside'],
                joint_central90=observed_distance <= cutoff, distance=observed_distance, cutoff=cutoff,
                high_distance_plus_one=(1 + sum(d >= observed_distance for d in distances)) / (len(rows) + 1))


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True, timeout=30).strip()


def eye():
    tick, cpu_start = stage_clock(3)
    frozen = read(OUT / 'STAGE2.json')
    assert frozen['status'] == 'FROZEN_BEFORE_EYE_ACCESS'
    assert read(OUT / 'STAGE1.json')['status'] == 'PASS'
    frozen_files = [*frozen['code'], *frozen['manifests'], frozen['protocol'], frozen['pilot'],
                    pin(OUT / 'STAGE2.json')]
    verify(frozen_files)
    pre = read(OUT / 'PROTOCOL.json')
    verify(pre['code_pins'] + pre['geometry_pins'])
    head = git('rev-parse', 'HEAD')
    for spec in frozen_files + pre['code_pins']:
        name = spec['path']
        assert git('rev-parse', f'{head}:{name}') == git('hash-object', name), name
    geometry = pre['geometry']
    lengths, forks = geometry['lengths'], geometry['opening_pairs']
    references = {}
    for model, spec in zip(MODELS, frozen['manifests'], strict=True):
        rows = {arm: [] for arm in ARMS}
        with (ROOT / spec['path']).open(newline='') as f:
            for row in csv.DictReader(f):
                assert row['model'] == model
                rows[row['arm']].append((int(row['E']), int(row['L'])))
        assert all(len(counts) == N_DRAWS['reference'] for counts in rows.values())
        references[model] = rows
    tick()
    checkpoint('EYE_ACCESS', 'EXPLORATORY_SINGLE_FROZEN_READ', path=EYE_PATH, freeze_commit=head)
    payload = (ROOT / EYE_PATH).read_bytes()
    bodies = parse_eye(payload, lengths)
    audit_basics(bodies, lengths, forks)
    observed = bitsets(bodies, forks)
    point = scores(observed)
    placements = {model: {arm: joint_placement(rows, point) for arm, rows in group.items()}
                  for model, group in references.items()}
    ends = protected_ends(lengths, forks)
    shuffles = []
    for index in range(EYE_SHUFFLES):
        trial, _ = shuffle(bodies, ends, Random(seed(f'eye/shuffle/{index}')), tick)
        audit_basics(trial, lengths, forks)
        shuffles.append(scores(bitsets(trial, forks)))
    separator = [group[arm]['E'] for group in placements.values() for arm in SEPARATORS]
    if all(point[0] < ref['central90'][0] for ref in separator):
        verdict = 'AGAINST_ONLY_SPACE_MOVES_UNDER_THE_FROZEN_PRIORS'
    elif any(placements['P'][arm]['E']['inside'] for arm in SEPARATORS):
        verdict = 'NO_CONTRADICTION_2082_BAND_DEFINITION_ARTEFACT'
    else:
        verdict = 'UNRESOLVED'
    tick()
    checkpoint('STAGE3', 'EXPLORATORY', verdict=verdict, raw_eye_reads=1, observed=observed,
               E=point[0], L=point[1], placements=placements, shuffle_scores=shuffles,
               shuffle_placement=joint_placement(shuffles, point), input_sha256=sha256(payload).hexdigest(),
               powered_followups=1, key_fits=0, cpu_seconds=process_time() - cpu_start)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('audit', 'pilot', 'reference', 'eye'))
    stage = parser.parse_args().stage
    {
        'audit': stage0,
        'pilot': lambda: measure('pilot', 1),
        'reference': lambda: measure('reference', 2),
        'eye': eye,
    }[stage]()


if __name__ == '__main__':
    main()
