"""Freeze and run the READERS716 practice pilot and its conditional panel."""
import argparse
import os
from pathlib import Path
import random
import signal
import subprocess

from fg1412_common import runtime_packet
from fg1412_sources import serialize
from lb1394_common import READERS, parse_packet, prefix_graph
from rd1452_common import (
    ASSETS, CASES, LIMIT, OUT, PANEL, PILOT, PYTHON, ROOT, WORK, checkpoint,
    child, elapsed, load, pin, setup, start_child, verify_pin, wait_children, write,
)
from rd1452_grade import evaluations
from rd1452_observe import observe

ARMS = ('spaced', 'free')
PILOT_CASES = ('en0', 'fi0')
PANEL_CASES = (*CASES, 'shuffled')
SHUFFLE_SEED = 1452_20261119
CLOSE_RESERVE = 300
NATIVE = WORK/'rdr'
TERMINALS = {'CAPPED', 'ALL', 'BEAM_EXHAUSTED', 'UNSAT'}
PROTOCOL = OUT/'PROTOCOL.json'


def shuffled():
    packet = parse_packet(WORK/'packets/en0.txt')
    rng = random.Random(SHUFFLE_SEED)
    copies, attempts = [], []
    for body in packet['ciphertext']:
        candidate = list(body)
        for attempt in range(1, 100_001):
            rng.shuffle(candidate)
            if tuple(candidate) != body and all(x != y for x, y in zip(candidate, candidate[1:])):
                break
        else:
            raise ValueError('Whole-message shuffle exhausted its redraw limit')
        assert sorted(candidate) == sorted(body)
        copies.append(candidate.copy())
        attempts.append(attempt)
    path = WORK/'packets/shuffled.txt'
    serialize(path, {**packet, 'ciphertext': copies}, SHUFFLE_SEED % (1 << 32))
    return dict(packet=pin(path), seed=SHUFFLE_SEED, attempts=attempts,
                rule='Shuffle every whole en0 ciphertext message and keep its multiset and original crib. Redraw changed rows until no adjacent symbols match.')


def freeze():
    stage0 = load(OUT/'STAGE0_PINS.json')
    assert load(OUT/'STAGE0.json')['status'] == load(OUT/'STAGE1.json')['status'] == 'PASS'
    assert not PROTOCOL.exists()
    code = [pin(path) for path in sorted((ROOT/'scripts').glob('rd1452_*'))]
    pins = code+stage0['selection']+stage0['assets']+stage0['historical']+[
        *(case[k] for case in stage0['cases'] for k in ('packet', 'answer') if k in case),
        *load(OUT/'STAGE1.json')['build'], pin(OUT/'STAGE0.json'), pin(OUT/'STAGE1.json'),
    ]
    write(PROTOCOL, dict(
        model='L1249, 29 cards, alphabet 27, 449/1027 prefix letters, unknown reset names and nonstructural action rows',
        purpose='Opened synthetic practice only. No Eye input, recovery-gate credit or family exclusion.',
        reader_symmetry='Fix reader 0 at coordinate 0 by global rotation. Nonzero advance normalizes to +1 at prime n. Retain residual stride at fixed advance; never quotient absent labels in search.',
        spaced_strides=stage0['symmetries']['allowed_29_strides'],
        free_layouts='Any distinct coordinates, with structural hole 28. Observer never supplies truth to either arm.',
        ordering='Use frozen frequent beam ranking and binary move/name order. At the first pending prefix emission, bind its letter in original observation order. Try ascending free sites (or ascending legal strides, committing the whole spaced layout). At a determined suffix emission site with unknown letter, try unbound letters in ascending order. After all emissions try ascending absent letters/sites for legal witness completion. Reader choices gain no score bonus and use ordinary depth/serial ties.',
        search='Frozen S and four-gram tables, 20,000 configured beam and 256 MiB state-estimate formula. All distinct witness records streamed passively. Original top-1,000 cache remains.',
        selection='C1 tries R2 (20, 98% pairwise to consensus-nearest, floor -2.46), then S-margin R0 with the pinned 1404 worst-message guard, else abstains.',
        newest_fresh_context=dict(step=1412, cap_seconds=14400, result='R2 4/4 exact; matched null clean'),
        pilot=dict(seconds=PILOT, cases=PILOT_CASES, arms=('clamped', *ARMS),
                   go='At least one physical certificate by 600 s, or a planted branch still live at 600 s at >=0.25 of the same-plant clamped expanded-node rate. R-SPACED has no planted branch when truth is off-layout.'),
        panel=dict(cases=PANEL_CASES, order=ARMS, cutoffs=PANEL, limit_measured_awake=LIMIT,
                   acceptance='At least 1007/1027; each residual certified by legal exact replay of both keys, same all-nine ciphertext. Off-layout plants are controls. Null and shuffle require C1 abstention and zero certificates at the readability floor.',
                   drop_order=['R-FREE 4800', 'R-FREE Finnish plants', 'SHUFFLED 4800',
                               'Additional 4800 s cutoffs, preserving 1200 s coverage where possible'],
                   handoff='At least 3/4 plant passes at a common cutoff and both controls clean for that arm. Prepare a sealed fresh practice gate handoff without submission.'),
        watchdog=dict(active_solver_workers=2, rss_bytes=4*(1 << 30), disk_floor_bytes=6*(1 << 30)),
        shuffle=shuffled(), pins=pins))


def require_published():
    spec = load(PROTOCOL)
    for item in [*spec['pins'], spec['shuffle']['packet']]:
        verify_pin(item)
    rel = str(PROTOCOL.relative_to(ROOT))
    commit = subprocess.check_output(['git', 'log', '-1', '--format=%H', '--', rel],
                                     cwd=ROOT, timeout=20, text=True).strip()
    if not commit:
        raise RuntimeError('Missing committed freeze')
    committed = subprocess.check_output(['git', 'show', f'{commit}:{rel}'], cwd=ROOT, timeout=20)
    if committed != PROTOCOL.read_bytes():
        raise RuntimeError('Working protocol differs from committed freeze')
    subprocess.run(['git', 'merge-base', '--is-ancestor', commit, 'origin/main'],
                   cwd=ROOT, timeout=20, check=True)
    return commit


def input_packet(case, arm, seconds, target):
    source = WORK/'packets'/f'{case}.txt'
    parsed = parse_packet(source)
    runtime_packet(source, target, seconds, parsed['language'], ASSETS)
    if arm == 'clamped':
        return
    lines = target.read_text().splitlines()
    _, edge, observations = prefix_graph(parsed['ciphertext'], parsed['crib'])
    offset = 3+len(READERS)+len(edge)
    r_to_x = {site: x for x, site in enumerate(READERS)}
    for i, (state, site, card) in enumerate(observations, offset):
        assert tuple(map(int, lines[i].split())) == (state, site, card)
        lines[i] = f'{state} {r_to_x[site]} {card}'
    target.write_text('\n'.join(lines)+'\n')


def summarize(case, arm, cap, native):
    status = load(native)
    assert status['status'] in TERMINALS
    evals = evaluations(case, arm, native, (PILOT,) if cap == PILOT else
                       tuple(cutoff for cutoff in PANEL if cutoff <= cap))
    trace = observe(case, arm, native)
    assert trace['logged_expansions'] == status['expanded']
    if trace['layout_supported']:
        assert trace['deepest_expanded'] is not None or trace['cutoff'] is not None
        assert trace['cutoff'] is not None or trace['eviction'] is not None or trace['reached_leaf'], trace
    artifacts = [pin(path) for path in [native, *sorted(native.parent.glob('native.json.*'))] if path.is_file()]
    write(native.parent/'summary.json', dict(
        case=case, arm=arm, case_budget=cap, native_status=status['status'], evaluations=evals,
        observer=trace, expanded=status['expanded'], nodes_per_second=status['expanded']/status['elapsed_seconds'],
        native_seconds=status['elapsed_seconds'], peak_rss_bytes=status['peak_rss_bytes'],
        frontier_cap=status['frontier_cap'], frontier_peak=status['frontier_peak'],
        beam_pruned=status['beam_pruned'], artifacts=artifacts))


def batch(stage, jobs):
    """At most two native children. Observe and grade only after they exit."""
    active = []
    running = {}
    try:
        for arm, case, cap in jobs:
            directory = WORK/stage/arm/case
            directory.mkdir(parents=True, exist_ok=True)
            native = directory/'native.json'
            if native.exists():
                raise RuntimeError(f'Won’t overwrite a solver record: {native}')
            packet = directory/'input.txt'
            input_packet(case, arm, cap, packet)
            argv = [NATIVE, packet, native, '--reader-observe']
            if arm != 'clamped':
                argv.append(f'--rd-{arm}')
            active.append(start_child(argv, directory, cap+20))
            running[directory] = (arm, case, cap, native, packet)
    except BaseException:
        for process, *_ in active:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        wait_children(active)
        raise
    children = wait_children(active)
    result = []
    for directory, (arm, case, cap, native, packet) in running.items():
        receipt = children[directory]
        row = dict(case=case, arm=arm, case_budget=cap, solver=receipt, packet=pin(packet))
        if receipt['watchdog'] or receipt['returncode'] != 0:
            row.update(error='Solver watchdog or error', log=pin(directory/'log'))
        else:
            grading = child([PYTHON, '-B', Path(__file__), 'summarize', case, arm, str(cap), native],
                            directory/'grading', 180)
            if grading['watchdog'] or grading['returncode'] != 0:
                row.update(error='Offline observer or physical grading error', log=pin(directory/'grading/log'))
            else:
                row.update(load(directory/'summary.json'))
            row['grader'] = grading
        result.append(row)
    return result


def pilot():
    freeze_commit = require_published()
    checkpoint('STAGE2_START', freeze_commit=freeze_commit)
    all_rows = []
    for arm in ('clamped', *ARMS):
        all_rows.extend(batch('pilot', [(arm, case, PILOT) for case in PILOT_CASES]))
        checkpoint('PILOT_PROGRESS', rows=all_rows)
    rates = {r['case']: r['nodes_per_second'] for r in all_rows
             if r['arm'] == 'clamped' and 'nodes_per_second' in r}
    go = dict.fromkeys(ARMS, False)
    for row in all_rows:
        arm, case = row['arm'], row['case']
        if arm == 'clamped' or 'error' in row:
            continue
        rate = rates.get(case)
        row['clamped_rate_fraction'] = row['nodes_per_second']/rate if rate else None
        row['go'] = (row['evaluations'][0]['certificates'] > 0 or
                     (row['observer']['cutoff'] is not None and row['native_status'] == 'CAPPED' and
                      row['clamped_rate_fraction'] is not None and row['clamped_rate_fraction'] >= .25))
        go[arm] |= row['go']
    checkpoint('STAGE2', rows=all_rows, advance=go, freeze_commit=freeze_commit,
               status='ERROR' if any('error' in r for r in all_rows) else 'COMPLETE')
    return go


def time_estimate(plan):
    # Consecutive two-worker batches, with conservative startup and grading allowance.
    result = 0
    for arm in ARMS:
        jobs = [s for a, _, s in plan if a == arm]
        for i in range(0, len(jobs), 2):
            result += max(jobs[i:i+2])+75
    return result


def panel_plan(go, spare):
    plan = [(arm, case, PANEL[-1]) for arm in ARMS if go[arm] for case in PANEL_CASES]
    actions = [
        lambda a, c, s: (a, c, PANEL[0] if a == 'free' else s),
        lambda a, c, s: None if a == 'free' and c.startswith('fi') else (a, c, s),
        lambda a, c, s: (a, c, PANEL[0] if c == 'shuffled' else s),
    ]
    for action in actions:
        if time_estimate(plan) <= spare:
            break
        plan = [job for row in plan if (job := action(*row))]
    for i in reversed(range(len(plan))):
        if time_estimate(plan) <= spare:
            break
        arm, case, seconds = plan[i]
        if seconds == PANEL[-1]:
            plan[i] = (arm, case, PANEL[0])
    return plan


def panel(go):
    spare = LIMIT-elapsed()-CLOSE_RESERVE
    plan = panel_plan(go, spare)
    checkpoint('STAGE3_START', eligible=go, plan=plan, spare_awake_seconds=spare)
    if not any(go.values()):
        checkpoint('STAGE3', status='SKIPPED_PILOT_STOP', rows=[], passes={}, omitted=[])
        return
    panel_rows, omitted = [], []
    for arm in ARMS:
        jobs = [job for job in plan if job[0] == arm]
        for i in range(0, len(jobs), 2):
            group = jobs[i:i+2]
            if time_estimate(group) > LIMIT-elapsed()-CLOSE_RESERVE:
                omitted.extend(group)
                continue
            panel_rows.extend(batch('panel', group))
            checkpoint('PANEL_PROGRESS', rows=panel_rows, omitted=omitted)
    status = {}
    for arm in ARMS:
        if not go[arm]:
            continue
        data = {r['case']: r for r in panel_rows if r['arm'] == arm and 'evaluations' in r}
        status[arm] = {}
        for cutoff in PANEL:
            rows = {c: next((t for t in d['evaluations'] if t['seconds'] == cutoff), None)
                    for c, d in data.items()}
            plants = sum(bool(rows.get(c) and rows[c]['passes']) for c in CASES[:4]
                         if arm != 'spaced' or data.get(c, {}).get('observer', {}).get('layout_supported'))
            clean = all(rows.get(c) and rows[c]['clean_control'] for c in ('null_en0', 'shuffled'))
            status[arm][str(cutoff)] = dict(plants=plants, clean_controls=clean, passes=plants >= 3 and clean)
    checkpoint('STAGE3', status='COMPLETE', rows=panel_rows, omitted=omitted, passes=status)


def main():
    setup()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('freeze', 'pilot', 'panel', 'summarize'))
    parser.add_argument('rest', nargs='*')
    args = parser.parse_args()
    if args.command == 'freeze':
        freeze()
    elif args.command == 'pilot':
        pilot()
    elif args.command == 'panel':
        require_published()
        panel(load(OUT/'STAGE2.json')['advance'])
    else:
        case, arm, cap, native = args.rest
        summarize(case, arm, int(cap), Path(native))


if __name__ == '__main__':
    main()
