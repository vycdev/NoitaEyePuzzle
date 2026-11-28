"""Freeze, run and summarize the synthetic tie-graph size and family test."""

import argparse
from importlib.metadata import version
from statistics import median, quantiles
from time import process_time

from tz2034_runtime import OUT, ROOT, WORK, checkpoint, configure, pin, read, remaining, verified_json, write

configure()

from tz2034_model import ARMS, LAYOUT, PROTOCOL, SEPARATOR, Generator, book_specs
from tz2034_replay import TAGS, TIES, run as run_replay
from tz2034_solver import CAP, STATS, measure

configure()

THRESHOLD = 0.85
REPEATS = 4
LANGS = ('en', 'fi')
STAGES = {'pilot': 'STAGE1', 'fresh': 'STAGE2'}


def start_record(name, **data):
    remaining()
    if not (OUT / f'{name}.json').is_file():
        checkpoint(name, status='STARTED', **data)


def intake(generator):
    cases = {}
    for index, arm in enumerate(ARMS):
        lang = LANGS[index % 2]
        path = WORK / 'sheets' / 'intake' / f'intake-{arm}-{lang}1.json'
        if not path.is_file():
            write(path, generator.sheet(arm, lang, 1), compact=True)
        cases[arm] = read(path)['checks']
    return cases


def stage0():
    start_record('STAGE0_START')
    if not (OUT / 'REPLAY.json').is_file():
        run_replay()
    started = process_time()
    generator = Generator('intake', book_specs())
    cases = intake(generator)
    replay = read(OUT / 'REPLAY.json')
    old_glyphs = verified_json(replay['practice_pin'])
    tag = TAGS[1]
    comparison = measure(dict(ciphertext=old_glyphs[tag]['separator'], null_charts=None),
                         generator.layout['windows'])
    assert all(comparison['outcomes'][s]['value'] == replay['cases'][tag][s] for s in STATS)
    assert comparison['component_sizes'] == replay['cases'][tag]['component_sizes']
    checkpoint('STAGE0', status='PASS', replay_cases=list(replay['cases']), generator_controls=cases,
               generalized_solver_replay=tag, generalized_solver_fixture=comparison,
               stage_cpu_s=process_time() - started + replay['stage_cpu_s'])


def freeze():
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    remaining()
    assert intake(Generator('intake', book_specs())) == read(OUT / 'STAGE0.json')['generator_controls']
    files = ('tz2034_model.py', 'tz2034_replay.py', 'tz2034_run.py', 'tz2034_runtime.py',
             'tz2034_solver.py', 'tr2030_model.py', 'sc2029_model.py', 'sp2027_model.py',
             'wl2011_cases.py', 'ra1941_model.py', 'nj1775_model.py', 'el1774_model.py',
             'cd1917_intake.py', 'fm1577_common.py', 'ls1748_data.py', 'nj1775_run.py')
    checkpoint('FREEZE', status='FROZEN', model='tz2034-v1',
               inputs=[pin(f) for f in (TIES, LAYOUT, PROTOCOL)], books=book_specs(),
               sources=[pin(ROOT / 'scripts' / f) for f in files],
               versions={p: version(p) for p in ('ortools', 'python-sat')},
               arms=list(ARMS), language_draws={x: REPEATS for x in LANGS},
               book_slices={'intake': 'first quarter', 'pilot': 'second quarter', 'fresh': 'third quarter'},
               seed_scheme='SHA-256 tz2034-v1/{phase}/{arm}/{lang}{index} with per-draw suffixes. '
                           'Step 2011 source generator takes the same label with tz2034-v1 prefix.',
               family='One 83-card deck reset per body, 27 separated readers, shared +1 advance. '
                      'Separator moves only for space. FREE16 moves 16 cards for every token. '
                      'Independent support and derangement draws per token, conditioned on universal zero doubles.',
               null='Independent right-glyph permutations for all 18 windows over the 83 observed labels. '
                    'For a shared coordinate pair use the chart from its first listed support, '
                    'keep all original deletion supports, and score fixed classes on the unmodified keyed parent body.',
               stats=list(STATS), b_omitted='Endpoint trimming is a fifth optimization per sheet.',
               cut='The largest component, 10+ glyphs per side. The connected cut requires both induced sides connected.',
               budget=dict(cpu_seconds_per_sheet=CAP, max_processes=2, threads_per_solver=1,
                           order=['cut', 'A', 'C', 'connected'],
                           timeout='Each solve uses remaining CPU allowance as a conservative wall timeout. '
                                   'Capped objectives never contribute a numeric observation.'),
               rules=dict(auc_threshold=THRESHOLD,
                          auc='All 64 inter-arm comparisons with half credit for ties. '
                              'Choose orientation from pilot. Any nonexact values prevent a gate for that comparison.',
                          S='SEP6 versus SEP32 AUC >= 0.85, and all five medians weakly monotone in its direction '
                            'with strict change across the endpoints.',
                          F='SEP16 versus FREE16 AUC >= 0.85.',
                          N='At least one contrast endpoint versus RANDREL must attain oriented AUC >= 0.85. '
                            'Freeze the strongest qualifying anchor and its direction, using contrast order for ties.',
                          selection='Per gate select highest contrast AUC passing N, resolving ties by stats order.',
                          confirmation='Generate eight new sheets per selected arm plus RANDREL. '
                                       'Use the same statistic, orientation, median rule, null anchor and thresholds.',
                          eye='Report inclusive lower and upper empirical tails and linear 5th/95th percentiles. '
                              'For the prespecified statistic only, two-batch outside status uses the same tail, '
                              '16 exact values required, and <=1/16 as extreme for stronger portfolio advice.'))


def selected_arms(phase):
    if phase == 'pilot':
        return ARMS
    return tuple(read(OUT / 'FRESH_FREEZE.json')['arms'])


def jobs(phase):
    return [(arm, lang, i) for arm in selected_arms(phase) for lang in LANGS for i in range(1, REPEATS + 1)]


def case_paths(phase, arm, lang, i):
    name = f'{phase}-{arm}-{lang}{i}.json'
    return WORK / 'sheets' / phase / name, WORK / 'scored' / phase / name


def worker(phase, shard):
    remaining()
    frozen = read(OUT / 'FREEZE.json')
    for spec in frozen['inputs'] + frozen['sources']:
        verified_json(spec, decode=False)
    generator = Generator(phase, frozen['books'])
    for arm, lang, i in jobs(phase)[shard::2]:
        remaining()
        sheet_path, scored_path = case_paths(phase, arm, lang, i)
        if scored_path.is_file():
            continue
        started = process_time()
        if not sheet_path.is_file():
            write(sheet_path, generator.sheet(arm, lang, i), compact=True)
        sheet = read(sheet_path)
        row = measure(sheet, generator.layout['windows'])
        assert 0 <= row['cpu_s'] <= CAP + 0.5
        row.update(sheet=pin(sheet_path), arm=arm, language=lang, label=sheet['label'],
                   roundtrip=sheet['checks'], total_cpu_s=process_time() - started)
        write(scored_path, row, compact=True)
        print(sheet['label'], [(s, row['outcomes'][s].get('value', row['outcomes'][s]['status'])) for s in STATS],
              row['cpu_s'], flush=True)


def exact_values(rows, arm, stat):
    return [r['outcomes'][stat]['value'] for r in rows if r['arm'] == arm
            and r['outcomes'][stat]['status'] == 'EXACT']


def auc(low, high):
    if len(low) != len(high) or len(low) != REPEATS * len(LANGS):
        return None
    return sum((b > a) + 0.5 * (b == a) for a in low for b in high) / (len(low) * len(high))


def oriented(score, direction):
    if score is None:
        return None
    return score if direction == 1 else 1 - score


def monotone(data, stat, direction):
    values = [data[a][stat] for a in SEPARATOR]
    if any(len(v) != REPEATS * len(LANGS) for v in values):
        return False
    medians = [direction * median(v) for v in values]
    return medians[0] < medians[-1] and medians == sorted(medians)


def pilot_gates(data):
    results = {}
    for gate, (left, right) in dict(S=('SEP6', 'SEP32'), F=('SEP16', 'FREE16')).items():
        tests = {}
        for stat in STATS:
            signed = auc(data[left][stat], data[right][stat])
            direction = 1 if signed is None or signed >= 0.5 else -1
            primary = oriented(signed, direction)
            trend = monotone(data, stat, direction) if gate == 'S' else True
            null = {}
            for anchor in (left, right):
                score = auc(data[anchor][stat], data['RANDREL'][stat])
                null_dir = 1 if score is None or score >= 0.5 else -1
                null[anchor] = dict(signed_auc=score, direction=null_dir, auc=oriented(score, null_dir))
            anchor = max((left, right), key=lambda a: null[a]['auc'] or 0)
            primary_pass = primary is not None and primary >= THRESHOLD and trend
            null_pass = (null[anchor]['auc'] or 0) >= THRESHOLD
            tests[stat] = dict(auc=primary, signed_auc=signed, left=left, right=right, direction=direction,
                               trend=trend, primary_pass=primary_pass, null=null, null_pass=null_pass,
                               anchor=anchor, null_direction=null[anchor]['direction'],
                               qualified=primary_pass and null_pass)
        passing = [s for s in STATS if tests[s]['qualified']]
        selected = max(passing, key=lambda s: tests[s]['auc']) if passing else None
        results[gate] = dict(selected=selected, tests=tests)
    return results


def fresh_gates(data, selected):
    results = {}
    for gate, test in selected.items():
        s = test['stat']
        score = oriented(auc(data[test['left']][s], data[test['right']][s]), test['direction'])
        null = oriented(auc(data[test['anchor']][s], data['RANDREL'][s]), test['null_direction'])
        trend = monotone(data, s, test['direction']) if gate == 'S' else True
        results[gate] = dict(stat=s, auc=score, trend=trend, null_auc=null,
                             confirmed=(score or 0) >= THRESHOLD and trend and (null or 0) >= THRESHOLD)
    return results


def placement(values, value):
    if len(values) == 0:
        return dict(n=0)
    interval = [quantiles(values, n=20, method='inclusive')[i] for i in (0, 18)] if len(values) > 1 else None
    return dict(n=len(values), min=min(values), max=max(values), median=median(values),
                central_90=interval, le=sum(x <= value for x in values), ge=sum(x >= value for x in values),
                outside=('low' if value < interval[0] else 'high' if value > interval[1] else None)
                if interval is not None else None)


def replication(pilot, fresh, gates):
    signals = {}
    for gate, test in gates.items():
        s = test['stat']
        arms = SEPARATOR if gate == 'S' else ('SEP16', 'FREE16')
        for arm in arms:
            first, second = pilot[arm][s], fresh[arm][s]
            if first['n'] != 8 or second['n'] != 8:
                continue
            tail = first['outside']
            if tail is not None and second['outside'] == tail:
                key = 'le' if tail == 'low' else 'ge'
                total = first[key] + second[key]
                signals[f'{gate}:{arm}'] = dict(stat=s, tail=tail, total_extreme=total, total_sheets=16,
                                               portfolio_advice=test['confirmed'] and total <= 1)
    return signals


def collect(phase):
    remaining()
    rows = [read(case_paths(phase, *job)[1]) for job in jobs(phase)]
    assert len({r['sheet']['sha256'] for r in rows}) == len(rows)
    assert all(r['roundtrip']['roundtrip'] and r['roundtrip']['doubles'] == 0 for r in rows)
    data = {a: {s: exact_values(rows, a, s) for s in STATS} for a in selected_arms(phase)}
    eye = read(OUT / 'REPLAY.json')['cases']['eyes']
    position = {a: {s: placement(v, eye[s]) for s, v in metrics.items()} for a, metrics in data.items()}
    if phase == 'pilot':
        gates = pilot_gates(data)
        selected = {g: {'stat': gate['selected'], **gate['tests'][gate['selected']]}
                    for g, gate in gates.items() if gate['selected'] is not None}
        outside = {}
    else:
        selected = read(OUT / 'FRESH_FREEZE.json')['selected']
        gates = fresh_gates(data, selected)
        outside = replication(read(OUT / 'STAGE1.json')['eye_placement'], position, gates)
    scored = [{k: v for k, v in row.items() if k != 'roundtrip'} for row in rows]
    checkpoint(STAGES[phase], status='COMPLETE', sheets=len(rows), rows=scored, exact_values=data,
               eye_placement=position, gates=gates, selected=selected, outside_both_batches=outside,
               stage_cpu_s=sum(row['total_cpu_s'] for row in rows), solver_cpu_s=sum(row['cpu_s'] for row in rows),
               capped={a: {s: sum(r['outcomes'][s]['status'] == 'CAPPED' for r in rows if r['arm'] == a)
                           for s in STATS} for a in selected_arms(phase)})
    if phase == 'pilot':
        if selected:
            arms = set(SEPARATOR if 'S' in selected else ())
            if 'F' in selected:
                arms.update(('SEP16', 'FREE16'))
            arms.add('RANDREL')
            checkpoint('FRESH_FREEZE', status='FROZEN', selected=selected, arms=[a for a in ARMS if a in arms])
        else:
            checkpoint('STAGE2', status='SKIPPED', reason='No primary gate passed with its geometry-null requirement',
                       sheets=0, stage_cpu_s=0, solver_cpu_s=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('stage0', 'freeze', 'begin', 'worker', 'collect'))
    parser.add_argument('--phase', choices=tuple(STAGES), default='pilot')
    parser.add_argument('--shard', type=int, choices=(0, 1))
    args = parser.parse_args()
    if args.action == 'stage0':
        stage0()
    elif args.action == 'freeze':
        freeze()
    elif args.action == 'begin':
        start_record(f'{STAGES[args.phase]}_START', arms=selected_arms(args.phase), sheets=len(jobs(args.phase)))
    elif args.action == 'worker':
        if args.shard is None:
            parser.error('worker requires --shard')
        assert (OUT / f'{STAGES[args.phase]}_START.json').is_file()
        worker(args.phase, args.shard)
    else:
        collect(args.phase)


if __name__ == '__main__':
    main()
