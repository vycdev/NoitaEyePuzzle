"""Run the frozen Noita post-fork comparison and its gated exploratory reading."""

import argparse
from datetime import datetime, timezone
from functools import cache
from hashlib import sha256
from itertools import product
import json
from math import exp, sqrt
from pathlib import Path
from random import Random
from subprocess import check_output
from time import CLOCK_UPTIME_RAW, clock_gettime

import numpy as np
from scipy.stats import mannwhitneyu

from cz1759_model import prefix_lengths
from el1774_model import Practice
from fd1847_setup import book_for, digest, make_packet, pin, source_inputs
from fd1848_stat import CANDIDATES, ClusterDesign
from ls1748_data import encode
from mk1961_practice import build_bank
from nj1775_model import bank
from pl1988_model import (ARMS, BANDS, K, LANGUAGES, LOG_BAR, Likelihood, Profile,
                          Sheets, fit, seed, toy_checks)

REL = Path('results/postforklaw_1988_20261128')
OLD = Path('results/exploreye2_1872_20261126')
F1847 = Path('results/forkdrift_1847_20261126')
F1848 = Path('results/forkdrift2_1848_20261126')
F1850 = Path('results/forkdrift3_1850_20261126')
F1874 = Path('results/postfork_1874_20261126')
POSITIONS = Path('results/postdivtext_1274_20261110/TIES.json')
EYE = Path('data/derived/messages.json')
BOOKS = {'intake': {'en': 'en0', 'fi': 'fi0'}, 'development': {'en': 'en0', 'fi': 'fi0'},
         'pilot': {'en': 'en1', 'fi': 'fi1'}}
COUNTS = {'intake': 6, 'development': 200, 'pilot': 100}
SELECTED = CANDIDATES[2]
CODE = ('scripts/pl1988_model.py', 'scripts/pl1988_run.py')


def read(path):
    return json.loads(path.read_bytes())


def save(name, data):
    with (REL / name).open('x') as stream:
        json.dump(data, stream, indent=2, sort_keys=True, allow_nan=False)
        stream.write('\n')


@cache
def start():
    return read(REL / 'START.json')


def check():
    elapsed = clock_gettime(CLOCK_UPTIME_RAW) - start()['awake_anchor']
    if elapsed >= start()['cap_awake_seconds']:
        raise TimeoutError('Step 1988 reached its 10,800-second awake limit')
    return round(elapsed, 3)


def checkpoint(event, **fields):
    entry = dict(event=event, utc=datetime.now(timezone.utc).isoformat(), awake_seconds=check(), **fields)
    with (REL / 'CLOCK.jsonl').open('a') as stream:
        stream.write(json.dumps(entry) + '\n')
    print(entry, flush=True)


@cache
def geometry():
    g = read(F1850 / 'STAGE0.json')['geometry']
    assert g == read(F1848 / 'STAGE0.json')['geometry']
    return g


@cache
def corpora():
    specs, books = source_inputs()
    return specs, books, {i: encode(text, 27) for i, text in books.items()}


def replay_archive(profile):
    # Recount published positions, without importing or opening an Eye glyph reader.
    rows = read(POSITIONS)['cells']
    recorded = {(r['i'], r['j'], r['position'], r['L']) for r in rows}
    cells = read(F1874 / 'CELLS.json')
    assert len(recorded) == len(rows) == 98
    assert set(profile.eligible) == {tuple(row) for b in cells['B'][:3] for row in b}
    credited = {(body, clock) for i, j, clock, _ in recorded.intersection(profile.eligible)
                for body in (i, j)}
    result = read(OLD / 'xe1872_eye_forkdrift.json')['result']
    assert result == read(F1874 / 'STAGE0.json')['eye_replay']
    assert len(credited) == result['score'] == 34 and result['critical_count'] == 31
    assert result['tail'] == (1 + result['exceedances']) / (1 + result['null_draws']) == .003
    assert result['flag'] == (len(credited) >= result['critical_count'])
    return result


def replay_practice(profile):
    specs, books, _ = corpora()
    model = Practice(geometry()['frame'], books)
    design = ClusterDesign(geometry())
    assert set(design.edges) == set(profile.eligible)
    old, fresh = read(F1848 / 'DEVELOPMENT.json'), read(F1850 / 'PILOT.json')
    assert design.design_receipt == old['design'] == read(F1850 / 'PROTOCOL.json')['design']
    replays = []
    for (step, lang, score_rows, sources, cohort) in (
        (1848, 'en', old['records'], read(F1847 / 'PILOT.json')['fresh_source_records'], 'old_pilot'),
        (1850, 'fi', fresh['records'], fresh['fresh_sources'], None),
    ):
        expected = next(r for r in score_rows if (r['lang'], r['index'], r['law'], r.get('cohort'))
                        == (lang, 0, 'L1249', cohort))
        source = next(r for r in sources if (r['lang'], r['index']) == (lang, 0))
        seeds = source['seeds']
        spec = book_for(specs, lang, 0)
        text, offsets = model.source(spec, seeds['text'])
        assert spec['id'] == source['book'] and offsets == source['offset']
        assert digest(text) == source['source_sha256']
        readers = bank('no-adjacent', seeds['readers'])
        deck, meta = make_packet(text, model, readers, 'L1249', seeds['key'], None, check)
        assert meta['key_sha256'] in source['key_sha256s']
        score = design.evaluate(deck, (SELECTED,))[SELECTED]
        assert score == (expected['scores'][SELECTED] if step == 1848 else expected['score'])
        assert meta['glyph_sha256'] == expected['glyph_sha256']
        pair_rows = profile.per_pair(deck)
        counted = [sum(row[k] == 1 for row in pair_rows) for k in range(K)]
        assert counted == profile.count(profile.matched(deck)) == design.profile(deck, geometry())['matches'][:K]
        replays.append(dict(step=step, case=f'L1249/{lang}/0', glyph_sha256=meta['glyph_sha256'],
                            score={k: score[k] for k in ('count', 'tail', 'critical_count', 'exceedances')},
                            histogram_sha256=digest(score['null_histogram'])))
    archived = read(OLD / 'xe1872_replay_fork.json')['rows']
    assert all(row in archived for row in replays)
    return replays, design.design_receipt


def fragment_archive():
    paths = ((F1847 / 'PILOT.json', 'fresh_source_records'), (F1848 / 'DEVELOPMENT.json', 'new_sources'),
             (F1850 / 'PILOT.json', 'fresh_sources'), (F1874 / 'PRACTICE.json', 'sources'))
    hashes = set()
    for path, field in paths:
        archive = read(path)
        for row in archive[field]:
            hashes.update(row['fragments'])
    return hashes


def draw(phase, *, earlier=()):
    specs, _, tokens = corpora()
    g = geometry()
    profile = Profile(g)
    source_bank = fragment_archive()
    sheets = Sheets(g['frame'], source_bank)
    middles = {i: list(corpus[len(corpus) // 4:3 * len(corpus) // 4]) for i, corpus in tokens.items()}
    for prior in earlier:
        middle = middles[prior['book']]
        sheets.known_fragments.update(sha256(bytes(middle[p:p + sheets.width])).hexdigest()
                                      for p in prior['offsets'])
    for lang, i in product(LANGUAGES, range(COUNTS[phase])):
        label = f'{phase}/{lang}/{i}'
        book = specs[BOOKS[phase][lang]]['id']
        source, offsets, attempt = sheets.source(middles[book], label, check)
        readers = build_bank(Random(seed(f'{label}/readers')))
        arms = {}
        for arm in ARMS:
            glyphs = sheets.packet(source, arm, readers, seed(f'{label}/key/{arm}'), check,
                                   full_audit=phase == 'intake')
            matches = profile.count(profile.matched(glyphs))
            arms[arm] = dict(clocks=matches, bands=profile.summary(matches), glyph_sha256=digest(glyphs))
        yield dict(lang=lang, index=i, book=book, source_attempt=attempt, offsets=offsets,
                   source_sha256=digest(source), arms=arms)


def stage0():
    check()
    profile = Profile(geometry())
    assert len(profile.edges) == 864 and len(profile.eligible) == 765
    old = replay_archive(profile)
    replays, design = replay_practice(profile)
    intake = list(draw('intake'))
    save('STAGE0.json', dict(eye_archive=old, raw_eye_reads=0, practice_replays=replays,
                            profile_design=design, exposures=profile.exposure, tests=toy_checks(),
                            roundtrip_sheets={arm: len(intake) for arm in ARMS},
                            roundtrip_cells=len(intake) * len(ARMS) * sum(profile.lengths),
                            historical_fragment_hashes=len(fragment_archive()),
                            source_receipts=intake))
    checkpoint('stage0_complete', archive_score=old['score'], cutoff=old['critical_count'],
               exact_practice_replays=len(replays), synthetic_roundtrips=len(intake) * len(ARMS))


def freeze():
    checkpoint('stage1_start')
    specs, _, _ = corpora()
    pins = [p for paths in BOOKS.values() for p in paths.values()]
    selected = {tag: specs[tag] for tag in sorted(set(pins))}
    inputs = [F1850 / 'STAGE0.json', F1850 / 'PROTOCOL.json', F1848 / 'STAGE0.json',
              F1848 / 'DEVELOPMENT.json', F1847 / 'PILOT.json', F1850 / 'PILOT.json',
              F1874 / 'CELLS.json', F1874 / 'PRACTICE.json', F1874 / 'STAGE0.json', POSITIONS,
              OLD / 'xe1872_eye_forkdrift.json', OLD / 'xe1872_replay_fork.json',
              'results/editneigh2_1842_20261126/PROTOCOL.json',
              'results/endfield_1844_20261126/PROTOCOL.json', 'results/endfield2_1845_20261126/PROTOCOL.json',
              *CODE, 'scripts/eg1279_generator.py', 'scripts/mk1961_practice.py', 'scripts/pr1963_practice.py',
              'scripts/ra1941_model.py', 'scripts/el1774_model.py', 'scripts/fm1577_common.py',
              'scripts/fd1847_setup.py', 'scripts/fd1848_setup.py', 'scripts/fd1848_stat.py',
              'scripts/cz1759_model.py', 'scripts/cz1760_packets.py', 'scripts/os1967_handoff.py',
              'scripts/os1967_filter.py', 'scripts/op1975_handoff.py', 'scripts/op1975_count.cpp']
    save('PROTOCOL.json', dict(
        version='pl1988-v1', arms=ARMS, books=BOOKS, selected_books=selected, n_per_arm_language=COUNTS,
        inputs=[pin(p) for p in inputs], intake=pin(REL / 'STAGE0.json'),
        numerical_environment=dict(numpy=np.__version__),
        sampling='Same rebuilt prose root and nonadjacent bank across the four laws within each index. '
        'Use the 1847/1850 full literal-copy tree recipe on the middle half of the separately pinned editions, '
        'a known 27-token rank alphabet with space 26, every nominal span tested for literal ciphertext '
        'isomorphism between its two endpoints, and the exact zero-double conditioned generators. '
        'No profile-dependent filtering. Duplicate source-fragment hashes rejected before keys are drawn. '
        'No extra trailer glyph. Full SHA-256 seed of pl1988-v1/<phase>/<lang>/<index>/<purpose>, '
        'where purposes are source/<attempt>, readers, and key/<arm>. Source cap 1000.',
        laws='Separator16 from 1963 unguarded control (one uniform legal width-16 space row, 26 plain advances), '
        'W4 exact four-site per-letter derangements except rank 0, L1249 even moves of endpoint defect 0 or 2 '
        'except rank 0, C0nd free rows. W4, L1249 and C0nd use 1847 draws and their universal zero-double '
        'conditioning. Reset per body, one shared physical key per sheet.',
        profile=dict(truth='Glyph equality for each pair at k=1..24 after its first differing glyph (k=0)',
                     bands=BANDS, mask='1874 B, same 765 edges as 1848; ignore edges with either copy cell',
                     features='Four masked pair-agreement counts, one per band'),
        likelihood='Four-dimensional Gaussian kernel mixture of the named development draws per arm and '
        'language, common bandwidth H = n^(-2/(d+4)) times pooled within-class covariance plus I. '
        'Likelihood ratios cancel the common normalizer. Language-specific ratios gate the pilot. '
        'Equal-weight language likelihood mixture also reported for an Eye reading.',
        gate=dict(ratio=10, minimum_true=70, maximum_false=5, n=100, exact_inclusive_thresholds=True,
                  separ_both_same_sheet_minimum=70, free_arm='descriptive, no additional gate'),
        planning='On a gate miss, resample independent held-out sheets at each class and language. '
        'Sum their two log ratios until n=256, 10,000 Monte Carlo replicates, seeded pl1988-v1/planning/<lang>. '
        'Report first n meeting the frozen point rates per pair and all comparisons, or >256. '
        'This illustration requires independent sheets and does not reopen the single-sheet gate.',
        eye_access=dict(path=str(EYE), stage='2 only after verified pilot pass', limit=1,
                        prior='All-nine lengths, fork tree, copy geometry and the published 1872 flag / '
                        'aggregate and early tie facts used. The joint four-law comparison is unexamined.',
                        handoff='For each k=1..24 record glyph equality iff letter equality under matching '
                        'space histories on [fork,clock). Early no-branch-space guard is a sufficient case. '
                        'Distinguish census coverage, mask status and conditional versus unconditional rows.')))
    checkpoint('protocol_frozen')


def verify_frozen(require_reference=False):
    protocol = read(REL / 'PROTOCOL.json')
    for row in [protocol['intake'], *protocol['inputs']]:
        assert pin(row['path']) == row
    assert protocol['n_per_arm_language'] == COUNTS and protocol['books'] == BOOKS
    if require_reference:
        seal = read(REL / 'REFERENCE_SEAL.json')
        assert seal['protocol'] == pin(REL / 'PROTOCOL.json')
        assert seal['reference'] == pin(REL / 'REFERENCE.json')
        assert seal['development'] == pin(REL / 'DEVELOPMENT.jsonl')
    return protocol


def save_lines(name, records):
    with (REL / name).open('x') as stream:
        for row in records:
            stream.write(json.dumps(row, separators=(',', ':'), allow_nan=False) + '\n')


def load_lines(name):
    with (REL / name).open() as stream:
        return [json.loads(line) for line in stream]


def development():
    checkpoint('development_start')
    verify_frozen()
    records = list(draw('development', earlier=read(REL / 'STAGE0.json')['source_receipts']))
    rows = {lang: {arm: [r['arms'][arm]['bands'] for r in records if r['lang'] == lang]
                   for arm in ARMS} for lang in LANGUAGES}
    save_lines('DEVELOPMENT.jsonl', records)
    save('REFERENCE.json', fit(rows))
    save('REFERENCE_SEAL.json', dict(protocol=pin(REL / 'PROTOCOL.json'), reference=pin(REL / 'REFERENCE.json'),
                                    development=pin(REL / 'DEVELOPMENT.jsonl'), holdout_drawn=False))
    checkpoint('development_complete', sheets=len(records) * len(ARMS), reference_frozen=True)


def wilson(hits, n):
    p = hits / n
    z = 1.959963984540054
    den = 1 + z*z/n
    mid = (p + z*z/(2*n)) / den
    radius = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return [max(0, mid-radius), min(1, mid+radius)]


def pair_counts(left, right):
    # Both arrays are log LR(left law : right law) on their corresponding truth.
    return dict(left_true=int(sum(left >= LOG_BAR)), right_true=int(sum(right <= -LOG_BAR)),
                left_false=int(sum(left <= -LOG_BAR)), right_false=int(sum(right >= LOG_BAR)))


def pass_rates(counts, n):
    return all(10 * counts[f'{side}_true'] >= 7 * n and 20 * counts[f'{side}_false'] <= n
               for side in ('left', 'right'))


def planning(logs, lang):
    rng = np.random.default_rng(seed(f'planning/{lang}'))
    n_trials = 10_000
    alternatives = ARMS[1:3]
    totals = {arm: np.zeros((n_trials, len(alternatives))) for arm in ARMS[:3]}
    first = dict.fromkeys((*alternatives, 'joint'))
    rates = {}
    for n in range(1, 257):
        check()
        for arm, total in totals.items():
            values = logs[arm]
            total += values[rng.integers(len(values), size=n_trials)]
        checks = {}
        for k, arm in enumerate(alternatives):
            counts = pair_counts(totals[ARMS[0]][:, k], totals[arm][:, k])
            rates[arm] = {label: v / n_trials for label, v in counts.items()}
            checks[arm] = pass_rates(counts, n_trials)
            if checks[arm] and first[arm] is None:
                first[arm] = dict(sheets=n, rates=rates[arm])
        joint = int(np.sum(np.all(totals[ARMS[0]] >= LOG_BAR, axis=1)))
        if all(checks.values()) and 10 * joint >= 7 * n_trials and first['joint'] is None:
            first['joint'] = dict(sheets=n, separator_joint=joint/n_trials)
    return dict(first=first, cap=256, replicates=n_trials, rates_at_cap=rates,
                joint_at_cap=joint/n_trials,
                mean_log_ratio_by_law={arm: values.mean(axis=0).tolist() for arm, values in logs.items()})


def grade(records):
    result = {}
    needed = {}
    passed = True
    sep = ARMS[0]
    for lang in LANGUAGES:
        by_arm = {arm: [row['arms'][arm]['log_density'] for row in records if row['lang'] == lang]
                  for arm in ARMS}
        ratios = {arm: np.array([[logs[sep] - logs[other] for other in ARMS[1:3]] for logs in rows])
                  for arm, rows in by_arm.items()}
        n = len(by_arm[sep])
        assert n == COUNTS['pilot'] and all(len(rows) == n for rows in by_arm.values())
        contrasts = {}
        for left_i, left in enumerate(ARMS):
            for right in ARMS[left_i + 1:]:
                a = np.array([scores[left] - scores[right] for scores in by_arm[left]])
                b = np.array([scores[left] - scores[right] for scores in by_arm[right]])
                counts = pair_counts(a, b)
                contrasts[f'{left}:{right}'] = dict(**counts, auc=float(mannwhitneyu(a, b).statistic/n**2),
                                                   wilson95={k: wilson(v, n) for k, v in counts.items()},
                                                   left_median_log_lr=float(np.median(a)),
                                                   right_median_log_lr=float(np.median(b)))
                if left == sep and right in ARMS[1:3]:
                    passed &= pass_rates(counts, n)
        joint = int(np.sum(np.all(ratios[sep] >= LOG_BAR, axis=1)))
        passed &= 10 * joint >= 7 * n
        hit = {arm: sum(logs[arm] > max(v for k, v in logs.items() if k != arm)
                        for logs in rows) for arm, rows in by_arm.items()}
        result[lang] = dict(n=n, contrasts=contrasts, separator_joint=joint, first_rank=hit)
        needed[lang] = ratios
    sizing = {lang: planning(needed[lang], lang) for lang in LANGUAGES} if not passed else None
    return bool(passed), result, sizing


def pilot():
    checkpoint('pilot_start')
    verify_frozen(require_reference=True)
    history = [*read(REL / 'STAGE0.json')['source_receipts'], *load_lines('DEVELOPMENT.jsonl')]
    model = Likelihood(read(REL / 'REFERENCE.json'))
    records = []
    for record in draw('pilot', earlier=history):
        for row in record['arms'].values():
            row['log_density'] = model.scores(row['bands'])[record['lang']]
        records.append(record)
    save_lines('PILOT_PROFILES.jsonl', records)
    passed, calibration, sizing = grade(records)
    save('PILOT.json', dict(passed=passed, calibration=calibration, sizing=sizing,
                            profiles=pin(REL / 'PILOT_PROFILES.jsonl'),
                            reference=pin(REL / 'REFERENCE.json'), raw_eye_reads=0))
    checkpoint('stage1_complete', passed=passed, pilot_sheets=len(records) * len(ARMS), raw_eye_reads=0)


def eye_handoff(glyphs, profile):
    eligible = set(profile.eligible)
    rows = [dict(cells=[[i, t], [j, t]], pre_read_space_interval=[fork, t],
                 relation='equal' if glyphs[i][t] == glyphs[j][t] else 'different',
                 score_eligible=(i, j, t, fork) in eligible,
                 covered_by_prior_depths=[d for d in (9, 12, 18, 24) if t < d])
            for i, j, t, fork in profile.edges]
    return dict(rule='When the two space histories coincide on [fork,clock), these reads are from the same '
                'pre-emission deck. Before either branch can have emitted a space, the guard holds. '
                'The current read may be a space. k=1 already depends on what was emitted at the fork. '
                'No row is asserted without its space-history guard.',
                prior='1967 schedule handoff already derives equalities for matching histories through 24 '
                'cells and adds offset pins. 1975 also enforces pairwise compatibility through depth 12. '
                'This handoff directly materializes both glyph relations across forks for a solver, '
                'extending their coordinate reach beyond clock 23; no new mechanical premise.',
                guaranteed_unconditionally=0, guarded_rows=rows)


def stage2():
    checkpoint('stage2_start')
    verify_frozen(require_reference=True)
    pilot_result = read(REL / 'PILOT.json')
    assert pilot_result['reference'] == pin(REL / 'REFERENCE.json')
    assert pilot_result['profiles'] == pin(REL / 'PILOT_PROFILES.jsonl')
    if not pilot_result['passed']:
        save('STAGE2.json', dict(status='GATED', raw_eye_reads=0, eye_ratios=None,
                                 crib_pairs_released=0, readable_text=False, puzzle_key_fitted=False))
        checkpoint('stage2_complete', status='GATED', raw_eye_reads=0)
        return
    passed, calibration, _ = grade(load_lines('PILOT_PROFILES.jsonl'))
    assert passed and calibration == pilot_result['calibration']
    save('EYE_ACCESS.json', dict(path=str(EYE), protocol=pin(REL / 'PROTOCOL.json'),
                                 pilot=pin(REL / 'PILOT.json'), attempts_allowed=1))
    physical = sorted(read(EYE)['messages'].items(), key=lambda row: row[1]['engine_id'])
    assert [name for name, _ in physical] == geometry()['names']
    glyphs = [row['values'][1:] for _, row in physical]
    assert digest(glyphs) == geometry()['body_sha256']
    profile = Profile(geometry())
    assert prefix_lengths(glyphs) == profile.forks
    matches = profile.matched(glyphs)
    counts = profile.count(matches)
    observed = len({(body, t) for i, j, t, _ in matches for body in (i, j)})
    assert observed == read(REL / 'STAGE0.json')['eye_archive']['score']
    features = profile.summary(counts)
    scores = Likelihood(read(REL / 'REFERENCE.json')).scores(features)
    ratios = {lang: {arm: exp(values[arm] - values['C0nd']) for arm in ARMS}
              for lang, values in scores.items()}
    save('STAGE2.json', dict(status='EXPLORATORY', raw_eye_reads=1, readable_text=False,
                             puzzle_key_fitted=False, exposures=profile.exposure, profile=counts,
                             summary=features, pairs=profile.forks, per_pair=profile.per_pair(glyphs),
                             log_densities=scores, ratios_to_free=ratios, known_archive_score=observed))
    save('CRIB_GUARDS.json', eye_handoff(glyphs, profile))
    checkpoint('stage2_complete', status='EXPLORATORY', raw_eye_reads=1)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    commands = dict(intake=stage0, freeze=freeze, development=development, pilot=pilot, eye=stage2)
    parser.add_argument('stage', choices=commands)
    commands[parser.parse_args().stage]()
