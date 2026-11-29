"""Timed, practice-gated common deck-order screen for Noita's nine Eyes."""

import argparse
from datetime import datetime, timezone
from hashlib import sha256
from itertools import product
import json
import math
from pathlib import Path
from statistics import median
from subprocess import PIPE, check_output, run
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

from os2049_practice import (ARCHIVE, EYE, LANGUAGES, LEGACY_ORDER, N, REUSED, SIZES,
                            Practice, digest, geometry, inverse, mask_cells, read,
                            replay_reused, seed, selected_books, shuffled)
from sz1996_practice import BOOK_PROTOCOL, GEOMETRY

OUT = Path('results/orderscan_2049_20261128')
WORK = OUT / 'generated'
NATIVE = WORK / 'os2049_native'
SOURCE = Path('scripts/os2049_native.cpp')
BINARY_RECIPES = ['clang++', '-O3', '-std=c++17', '-Wall', '-Wextra', '-Werror', str(SOURCE), '-o', str(NATIVE)]
LEDGER = ('notes/IDEAS.md', 'data/research-map.json', 'notes/ADVCYCLE_20261126.md',
          'notes/SEPVALUE_20261128.md', 'notes/SHAREDCYCLE_20261128.md', 'notes/SPACESIZE_20261128.md',
          'notes/DECKANNEAL_20261128.md', 'notes/PHASEPOS_20261111.md',
          'notes/PROGRESSIVE_DECOMPOSITION_20261027.md', 'notes/RING_ASSIGNMENT_SOLVER_20261027.md')
INPUTS = (GEOMETRY, BOOK_PROTOCOL, ARCHIVE, LEGACY_ORDER, Path('scripts/os2049_run.py'),
          Path('scripts/os2049_practice.py'), SOURCE, Path('scripts/ws1993_cases.py'),
          Path('scripts/pl1988_model.py'), Path('scripts/sz1996_practice.py'),
          Path('scripts/ra1941_practice.py'), Path('scripts/el1774_model.py'),
          Path('scripts/sv1998_eye.py'), Path('scripts/fm1577_common.py'), Path('scripts/cd1917_intake.py'))
CONFIGS = [dict(objective=objective, depth=depth, cpu_budget_s=1.25, per_start=16384)
           for objective, depth in product(('pair', 'contrast'), (137, 64))]
STOP = read(OUT / 'START.json')['start_awake'] + read(OUT / 'START.json')['limit_awake_seconds']
STAGE0_STOP = STOP - 9000 + 1200


def utc():
    return datetime.now(timezone.utc).isoformat(timespec='milliseconds')


def now():
    return clock_gettime(CLOCK_UPTIME_RAW)


def elapsed():
    return round(now() - read(OUT / 'START.json')['start_awake'], 3)


def check(deadline=STOP):
    if now() >= min(deadline, STOP):
        raise TimeoutError('Reached the measured awake deadline')


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp') if path.is_relative_to(WORK) else WORK / 'tmp' / (path.name + '.tmp')
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n')
    tmp.replace(path)


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path), bytes=len(data), sha256=sha256(data).hexdigest())


def git(*arguments):
    return check_output(['git', *arguments], text=True, timeout=30).strip()


def checkpoint(stage, event, **fields):
    row = dict(stage=str(stage), event=event, utc=utc(), awake_seconds=elapsed(), **fields)
    with (OUT / 'CLOCK.jsonl').open('a') as stream:
        print(json.dumps(row, sort_keys=True), file=stream)
    print(json.dumps(row, sort_keys=True), flush=True)


def clock_glyphs(glyphs, mask):
    return [(glyphs[i][t], t) for i, t in mask]


def counts(events, positions, depth):
    histogram = [0] * N
    for glyph, t in events:
        if t < depth:
            histogram[(positions[glyph] - t) % N] += 1
    return histogram


def score(events, positions, config):
    histogram = counts(events, positions, config['depth'])
    collisions = sum(q * (q - 1) // 2 for q in histogram)
    if config['objective'] == 'pair':
        return collisions
    return 2 * collisions - sum(histogram[i] * histogram[(i + 1) % N] for i in range(N))


def native(events, config, deadline, mode='fit', positions=None, proposals=None):
    check(deadline)
    command = [str(NATIVE), mode, config['objective'], str(config['depth']),
               str(config['per_start']), str(config['cpu_budget_s']),
               str(proposals if proposals is not None else 2**63 - 1), str(seed('optimizer', 8))]
    payload = f'{len(events)}\n' + ''.join(f'{g} {t}\n' for g, t in events)
    if positions is not None:
        payload += ' '.join(map(str, positions)) + '\n'
    result = run(command, input=payload, stdout=PIPE, stderr=PIPE, text=True,
                 timeout=min(60, max(1, deadline - now())), check=True)
    summary, order = result.stdout.splitlines()
    value, trials, starts, seconds = summary.split()
    order = list(map(int, order.split()))
    assert sorted(order) == list(range(N)) and order[0] == 0
    assert int(value) == score(events, order, config)
    if mode == 'fit':
        assert 0 < int(trials) and int(trials) % 256 == 0
        assert float(seconds) <= config['cpu_budget_s'] + 0.05
    return dict(score=int(value), proposals=int(trials), starts=int(starts), cpu_s=float(seconds), positions=order)


def intake():
    check(STAGE0_STOP)
    archived = read(ARCHIVE)['framing']
    prior = read(LEGACY_ORDER)['eye']
    assert prior['path'] == str(EYE)
    assert git('rev-parse', f'HEAD:{EYE}') == prior['blob']
    layout = geometry()
    assert sum(archived['lengths']) == 1027
    for name in ('body_sha256', 'names', 'headers'):
        assert layout[name] == archived[name]
    for name in ('lengths', 'opening_tree', 'opening_pairs'):
        assert layout['frame'][name] == archived[name]
    mask, opening_cells = mask_cells()
    check0 = lambda: check(STAGE0_STOP)
    factory = Practice('intake', check0)
    round_trips, timing = [], process_time()
    for m in SIZES:
        packet = factory.plant(f'intake/{m}/en/0', 'en', m)
        events = clock_glyphs(packet['glyphs'], mask)
        truth = inverse(packet['reset'])
        full = [[(truth[g] - t) % N for t, g in enumerate(row)] for row in packet['glyphs']]
        distinct = len({x for row in full for x in row})
        if m == 0:
            assert distinct <= 27
            assert {x for row in full for x in row} <= set(packet['readers'])
            assert all([packet['readers'][letter] for letter in text] == observed
                       for text, observed in zip(packet['text'], full, strict=True))
        for config in CONFIGS:
            native(events, config, STAGE0_STOP, 'audit', truth)
        saved = WORK / 'sheets' / f'intake-{m}.json'
        save(saved, packet)
        round_trips.append(dict(size=m, body_cells=sum(map(len, full)), reset_site_values=distinct,
                                glyph_sha256=digest(packet['glyphs']), sheet=pin(saved)))
    reused = replay_reused()
    save(OUT / 'STAGE0.json', dict(status='COMPLETE', exact_duplicate=False, ledger_revision=git('rev-parse', 'HEAD'),
         ledger_paths=LEDGER, closest={
             '1854': 'short cycles of selected copy-window arrows',
             '1998': 'shifted site collision with 720 supplied geometry orders and 82 advances',
             '2042': 'learned order over copy-window arrows only',
             '1996/2034/2041': 'same-clock/wrap counts or copy relations without a free order of all body glyphs',
             '2046': 'learned order by forced physical replay with move supplied',
             '1293': 'phase statistics without a learned circular order, plus pure supplied-reader check',
             'October 27 progressive/ring': 'shifted independent-reader bank coverage with square tie-break or exponential weights, other move law and controls'},
         eye_integrity=dict(committed_blob=prior['blob'], archived_body_sha256=archived['body_sha256'],
                            archived_body_cells=1027, raw_reads=0,
                            detail='1852 and 1850 body receipts agree. Git tree identifies the same immutable input used for the 1998 physical replay. Fresh physical reconstruction is gated.'),
         books=selected_books('intake'), round_trips=round_trips, step2034_replay=reused,
         counts=dict(full=1027, independent_opening=opening_cells, kept=len(mask),
                     kept_before_clock64=sum(t < 64 for _, t in mask)),
         mask_sha256=digest(mask), independent_native_score_checks=len(CONFIGS) * len(SIZES),
         incremental_swap_checks=2048 * len(CONFIGS) * len(SIZES), python_replay_cpu_s=process_time() - timing))
    checkpoint(0, 'complete', round_trips=len(round_trips) + bool(reused), raw_eye_reads=0)


def draws(phase, deadline):
    def tick():
        check(deadline)

    # Only public books and their own held-out fragments reach the practice factory.
    excluded = [fragment for m in SIZES for fragment in read(WORK / 'sheets' / f'intake-{m}.json')['fragments']]
    factory = Practice(phase, tick, excluded)
    repeats = 4 if phase == 'development' else 10
    parents = {}
    for m, lang, i in product(SIZES, LANGUAGES, range(repeats)):
        label = f'{phase}/{m}/{lang}/{i}'
        plant = factory.plant(label, lang, m)
        if m == SIZES[i % len(SIZES)]:
            parents[lang, i] = plant
        yield plant
    # In the pilot, each size is the parent of two controls per language.
    for lang, i in product(LANGUAGES, range(repeats)):
        plant = parents[lang, i]
        yield shuffled(plant['glyphs'], plant['label'] + '/shuffle', lang)
        if phase == 'development' or i < repeats // 2:
            yield factory.w4(plant)
    if phase == 'development':
        for lang, i in product(LANGUAGES, range(repeats)):
            for m in SIZES:
                parent_label = f'{phase}/{m}/{lang}/{i}'
                if parent_label != parents[lang, i]['label']:
                    parent = read(packet_path(parent_label))
                    yield shuffled(parent['glyphs'], parent_label + '/shuffle', lang)
            parent = read(packet_path(f'{phase}/16/{lang}/{i}'))
            yield factory.w4(parent)


def packet_path(label):
    return WORK / 'sheets' / (label.replace('/', '-') + '.json')


def prepare(phase, deadline):
    manifest_path = OUT / ('DEV_INPUTS.json' if phase == 'development' else 'PILOT_INPUTS.json')
    if manifest_path.exists():
        manifest = read(manifest_path)
        assert all(pin(packet_path(row['label'])) == row['file'] for row in manifest)
        return manifest
    manifest = []
    glyphs_seen = set()
    for packet in draws(phase, deadline):
        label = packet['label']
        path = packet_path(label)
        glyph_hash = digest(packet['glyphs'])
        assert glyph_hash not in glyphs_seen
        glyphs_seen.add(glyph_hash)
        if path.exists():
            assert read(path) == packet
        else:
            save(path, packet)
        manifest.append(dict(label=label, language=packet['language'], arm=packet['arm'],
                             size=packet.get('size'), glyph_sha256=glyph_hash, file=pin(path)))
    save(manifest_path, manifest)
    return manifest


def saturate(manifest, config, deadline, phase):
    mask = mask_cells()[0]
    scores = []
    for index, item in enumerate(manifest):
        label = item['label']
        dest = WORK / 'fits' / f'{label.replace("/", "-")}.{digest(config)[:12]}.json'
        packet = read(packet_path(label))
        events = clock_glyphs(packet['glyphs'], mask)
        if dest.exists():
            result = read(dest)
            assert result['score'] == score(events, result['positions'], config)
        else:
            result = native(events, config, deadline)
            save(dest, result)
        scores.append(result)
        if (index + 1) % 25 == 0:
            print(f'{phase} {config["objective"]}/{config["depth"]}: {index + 1}/{len(manifest)}', flush=True)
    return scores


def neighbors(order, truth):
    return sum((order[b] - order[a]) % N == 1 for a, b in zip(truth, truth[1:] + truth[:1], strict=True))


def evaluate(manifest, fits, config, threshold):
    mask = mask_cells()[0]
    rows = []
    for item, fit in zip(manifest, fits, strict=True):
        row = dict(item, **{k: v for k, v in fit.items() if k != 'positions'},
                   fit_sha256=digest(fit['positions']), detected=fit['score'] >= threshold)
        if item['arm'] == 'plant':
            packet = read(packet_path(item['label']))
            row.update(true_score=score(clock_glyphs(packet['glyphs'], mask), inverse(packet['reset']), config),
                       correct_neighbors=neighbors(fit['positions'], packet['reset']))
        rows.append(row)
    return rows


def tally(rows):
    summary = {}
    for arm in ('plant', 'shuffle', 'W4'):
        for m in SIZES if arm == 'plant' else (None,):
            cells = [r for r in rows if (r['arm'], r['size']) == (arm, m)]
            summary[str(m) if m is not None else arm] = dict(n=len(cells), hits=sum(r['detected'] for r in cells),
                by_language={lang: [sum(r['detected'] for r in cells if r['language'] == lang),
                                    sum(r['language'] == lang for r in cells)] for lang in LANGUAGES},
                fitted_score=[min(r['score'] for r in cells), median(r['score'] for r in cells), max(r['score'] for r in cells)])
    return summary


def development():
    started = now()
    previous = next((json.loads(line) for line in (OUT / 'CLOCK.jsonl').read_text().splitlines()
                     if '"event": "start"' in line and '"stage": "1"' in line), None)
    deadline = min(STOP, started + 2700) if previous is None else min(STOP, STOP - 9000 + previous['awake_seconds'] + 2700)
    check(deadline)
    checkpoint(1, 'start', remaining_stage_s=round(deadline - now(), 3))
    manifest = prepare('development', deadline)
    candidates = []
    for config in CONFIGS:
        fits = saturate(manifest, config, deadline, 'development')
        null = sorted(fit['score'] for item, fit in zip(manifest, fits, strict=True) if item['arm'] != 'plant')
        threshold = null[math.ceil(0.95 * len(null)) - 1] + 1
        rows = evaluate(manifest, fits, config, threshold)
        summary = tally(rows)
        candidate = dict(config=config, threshold=threshold, summary=summary,
                         cpu_s=round(sum(r['cpu_s'] for r in rows), 6), scores=rows,
                         true_score_detectable={str(m): sum(r['true_score'] >= threshold for r in rows if r['size'] == m) for m in SIZES})
        save(WORK / f'dev-{config["objective"]}-{config["depth"]}.json', candidate)
        candidates.append(candidate)
        print(config, threshold, {k: x['hits'] for k, x in summary.items()}, flush=True)
    save(OUT / 'STAGE1.json', dict(candidates=candidates, books=selected_books('development'),
         total_cpu_s=round(sum(c['cpu_s'] for c in candidates), 6), threshold_method='1 + nearest-rank pooled dev-control 95th percentile',
         deadline_awake=deadline))
    checkpoint(1, 'development_complete', configs=len(candidates), sheets_per_config=len(manifest))


def freeze():
    dev = read(OUT / 'STAGE1.json')
    check(dev['deadline_awake'])
    assert not (OUT / 'FREEZE.json').exists() and not (OUT / 'PILOT_INPUTS.json').exists()
    assert not list((WORK / 'sheets').glob('pilot-*.json'))

    def preference(candidate):
        s = candidate['summary']
        sizes = [s[str(m)]['hits'] for m in SIZES[1:]]
        control_ok = s['shuffle']['hits'] / s['shuffle']['n'] <= .1 and s['W4']['hits'] / s['W4']['n'] <= .2
        return (control_ok, sum(x >= 7 for x in sizes), sum(sizes), s['0']['hits'],
                -s['shuffle']['hits'] - s['W4']['hits'])

    best = max(dev['candidates'], key=preference)
    save(OUT / 'FREEZE.json', dict(version='os2049-v1', config=best['config'], threshold=best['threshold'],
        dev_inputs=pin(OUT / 'DEV_INPUTS.json'), dev_scores=pin(OUT / 'STAGE1.json'),
        objective=dict(pair='sum of within-site unordered observation pairs',
                       contrast='twice pair score minus sum of adjacent-bin count products around the ring'),
        budget='One native process per sheet, same measured process CPU cap including setup, timer checked every 256 proposals',
        build_command=BINARY_RECIPES, build=pin(NATIVE), pinned_inputs=[pin(p) for p in INPUTS],
        repo_revision=git('rev-parse', 'HEAD'), mask_sha256=digest(mask_cells()[0]),
        mask='one cell per transitive opening/copy class, earliest physical clock then lowest body index',
        seed_namespace='os2049-v1 plus separately namespaced step 1988 source sampler labels',
        optimizer_seed=seed('optimizer', 8), dev_selection='Prefer configs under scaled false-alarm caps, then most nonzero sizes with >=7/8 dev hits, total nonzero hits, m0 hits, and fewer control flags, in that order. Ties keep grid order.',
        pilot=dict(sizes=SIZES, per_size_per_language=10, shuffles=20, W4=10, books=selected_books('pilot'),
                   powered_at_least=16, shuffle_max=2, W4_max=2,
                   gate='At least one nonzero size powered with both control caps satisfied',
                   controls='Balanced parents cycle through all five sizes. Each shuffle keeps the per-body counts, opening through the fork and zero doubles. Each W4 keeps its matching parent source, reset and reader bank.'),
        eye=dict(path=str(EYE), prior_blob=read(LEGACY_ORDER)['eye']['blob'], access='Gate P only, physical replay once then one fitted score',
                 unexamined='Maximized masked shifted-site collision score under one unrestricted cyclic order, no bank, names or move supplied',
                 prior_all_nine='Lengths, opening tree, copy geometry used only to choose mask, zero doubles, framed digest and source blob ID',
                 shuffles=20, upper_tail='(1 + reference scores >= Eye score) / 21',
                 bracket='Detection is consistent with sizes up to the largest powered margin; no detection disfavors the powered sizes under the measured prior. Tested grid only; neither outcome supplies a recovery constraint outside this calibration.')))
    checkpoint(1, 'freeze_complete', config=best['config'], threshold=best['threshold'], freeze=pin(OUT / 'FREEZE.json'))


def verified_freeze():
    plan = read(OUT / 'FREEZE.json')
    for spec in [plan['build'], plan['dev_inputs'], plan['dev_scores'], *plan['pinned_inputs']]:
        assert pin(Path(spec['path'])) == spec, spec
    assert digest(mask_cells()[0]) == plan['mask_sha256']
    return plan


def gates(rows, protocol):
    assert len(rows) == len({r['label'] for r in rows}) == 130
    totals = tally(rows)
    for m in protocol['sizes']:
        assert all(v[1] == protocol['per_size_per_language'] for v in totals[str(m)]['by_language'].values())
    assert totals['shuffle']['n'] == protocol['shuffles'] and totals['W4']['n'] == protocol['W4']
    powered = [m for m in protocol['sizes'] if totals[str(m)]['hits'] >= protocol['powered_at_least']]
    control_ok = totals['shuffle']['hits'] <= protocol['shuffle_max'] and totals['W4']['hits'] <= protocol['W4_max']
    return totals, powered, control_ok, control_ok and any(m >= 2 for m in powered)


def pilot():
    check()
    assert not (OUT / 'STAGE2.json').exists()
    plan = verified_freeze()
    config = plan['config']
    checkpoint(2, 'start', remaining_total_s=round(STOP - now(), 3), freeze=pin(OUT / 'FREEZE.json'))
    manifest = prepare('pilot', STOP)
    fits = saturate(manifest, config, STOP, 'pilot')
    sealed = WORK / 'PILOT_FITS.json'
    save(sealed, [dict(label=item['label'], **fit) for item, fit in zip(manifest, fits, strict=True)])
    fit_pin = pin(sealed)
    checkpoint(2, 'fits_sealed', sheets=len(fits), fits=fit_pin)
    rows = evaluate(manifest, fits, config, plan['threshold'])
    scores_path = OUT / 'PILOT_SCORES.json'
    save(scores_path, rows)
    totals, powered, control_ok, passed = gates(rows, plan['pilot'])
    true_comparison = {}
    for m in SIZES:
        size_rows = [r for r in rows if r['size'] == m]
        detected = [r for r in size_rows if r['detected']]
        neighbors_matched = [r['correct_neighbors'] for r in detected]
        true_comparison[str(m)] = dict(total=len(size_rows), detected=len(detected),
            true_score_detected=sum(r['true_score'] >= plan['threshold'] for r in size_rows),
            true_score_range=[min(r['true_score'] for r in size_rows), max(r['true_score'] for r in size_rows)],
            detected_correct_neighbors=dict(denominator=83, each=neighbors_matched,
                 median=median(neighbors_matched) if neighbors_matched else None),
            detected_fitted_minus_true=[r['score'] - r['true_score'] for r in detected])
    save(OUT / 'STAGE2.json', dict(passed=passed, powered=powered, control_caps_met=control_ok,
        threshold=plan['threshold'], summary=totals, true_order_comparison=true_comparison,
        native_cpu_s=round(sum(r['cpu_s'] for r in rows), 6), pilot_scores=pin(scores_path),
        sealed_fit_sha256=fit_pin['sha256'], inputs=pin(OUT / 'PILOT_INPUTS.json'),
        freeze=pin(OUT / 'FREEZE.json')))
    checkpoint(2, 'complete', passed=passed, powered=powered, hits={k: v['hits'] for k, v in totals.items()})


def eye():
    check()
    assert not (OUT / 'STAGE3.json').exists() and not (OUT / 'EYE_ACCESS.json').exists()
    plan = verified_freeze()
    pilot_report = read(OUT / 'STAGE2.json')
    assert pin(OUT / 'FREEZE.json') == pilot_report['freeze']
    assert pin(OUT / 'PILOT_SCORES.json') == pilot_report['pilot_scores']
    _, powered, controls, passed = gates(read(OUT / 'PILOT_SCORES.json'), plan['pilot'])
    assert (powered, controls, passed) == (pilot_report['powered'], pilot_report['control_caps_met'], pilot_report['passed'])
    checkpoint(3, 'start', gate_passed=passed, remaining_total_s=round(STOP - now(), 3))
    if not passed:
        save(OUT / 'STAGE3.json', dict(status='GATED', raw_eye_reads=0, eye_score=None, bracket=None,
                                     readable_text=False, reason='Gate P failed'))
        checkpoint(3, 'gated', raw_eye_reads=0)
        return

    # Reserve the one physical Eye replay before opening the source. Never save the fitted order.
    assert STOP - now() > 120
    assert git('rev-parse', f'HEAD:{EYE}') == plan['eye']['prior_blob']
    save(OUT / 'EYE_ACCESS.json', dict(access_limit=1, start_utc=utc(), freeze=pilot_report['freeze'],
                                     path=str(EYE), previously_known=plan['eye']['prior_all_nine'],
                                     unexamined=plan['eye']['unexamined']))
    from sv1998_eye import replay
    archive = read(ARCHIVE)['framing']
    glyphs = replay(EYE.read_bytes(), plan['eye']['prior_blob'], archive)
    mask = mask_cells()[0]
    config = plan['config']
    eye_fit = native(clock_glyphs(glyphs, mask), config, STOP)
    eye_fit.pop('positions')
    references = []
    for i in range(plan['eye']['shuffles']):
        control = shuffled(glyphs, f'eye/shuffle/{i}')
        fit = native(clock_glyphs(control['glyphs'], mask), config, STOP)
        fit.pop('positions')
        references.append(dict(label=control['label'], **fit))
    detected = eye_fit['score'] >= plan['threshold']
    largest = max(powered)
    count = sum(ref['score'] >= eye_fit['score'] for ref in references)
    brackets = ('Consistent with a small space move, at most the largest powered tested size' if detected else
                'Separator space moves up to the largest powered tested size are disfavored at the pilot power')
    save(OUT / 'STAGE3.json', dict(status='EXPLORATORY', raw_eye_reads=1, raw_eye_fits=1, readable_text=False,
        body_cells=sum(map(len, glyphs)), rebuilt_body_sha256=digest(glyphs), fit=eye_fit,
        score=eye_fit['score'], threshold=plan['threshold'], flagged=detected, references=references,
        empirical_upper_tail=[1 + count, 1 + len(references)],
        shuffle_flags=sum(ref['score'] >= plan['threshold'] for ref in references),
        powered_sizes=powered, largest_powered_m=largest, bracket=brackets,
        native_cpu_s=round(eye_fit['cpu_s'] + sum(r['cpu_s'] for r in references), 6)))
    checkpoint(3, 'complete', raw_eye_reads=1, score=eye_fit['score'], flagged=detected)


def main():
    actions = {'intake': intake, 'development': development, 'freeze': freeze, 'pilot': pilot, 'eye': eye}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=actions)
    args = parser.parse_args()
    actions[args.stage]()


if __name__ == '__main__':
    main()
