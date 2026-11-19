"""Run and grade the conditional READVOTE practice pilot, panel and ablation."""
from itertools import batched
from pathlib import Path
import signal
import os
import sys

from fg1412_common import runtime_packet
from lb1394_common import parse_packet
from rv1454_bite import BITE_CASES, PLANTS, REPLANTS
from rv1454_common import (
    ASSETS, LIMIT, OUT, PANEL, PILOT, PYTHON, WORK, checkpoint, child, elapsed,
    load, pin, setup, start_child, wait_children, write,
)
from rv1454_exactness import NATIVE
from rv1454_grade import evaluations
from rv1454_observe import observe
from rv1454_publish import ARCHIVE, require_published

PILOT_CASES = ('en0', 'fi0')
CONTROLS = ('null_en0', 'shuffled')
ROWS = (*BITE_CASES, *CONTROLS)
CLOSE_RESERVE = 310
FLAGS = dict(prop=('--rv-prop',), vote=('--rv-vote',), combined=('--rv-prop', '--rv-vote'))
TERMINALS = {'CAPPED', 'ALL', 'BEAM_EXHAUSTED', 'UNSAT'}


def summarize(case, arm, cap, native):
    status = load(native)
    assert status['status'] in TERMINALS, status['status']
    cuts = (PILOT,) if cap == PILOT else tuple(c for c in PANEL if c <= cap)
    results = evaluations(case, arm, native, cuts)
    trace = observe(case, arm, native)
    assert trace['logged_expansions'] == status['expanded']
    if trace['layout_supported']:
        assert trace['deepest_expanded'] is not None, trace
        assert any(trace[k] for k in ('cutoff', 'eviction', 'reached_leaf')), trace
    artifacts = [pin(p) for p in [native, *sorted(native.parent.glob('native.json.*'))] if p.is_file()]
    write(native.parent / 'summary.json', dict(
        case=case, arm=arm, case_budget=cap, native_status=status['status'], evaluations=results,
        observer=trace, expanded=status['expanded'],
        nodes_per_second=status['expanded']/status['elapsed_seconds'],
        native_seconds=status['elapsed_seconds'], peak_rss_bytes=status['peak_rss_bytes'],
        frontier_cap=status['frontier_cap'], frontier_peak=status['frontier_peak'],
        beam_pruned=status['beam_pruned'], scored_enqueues=status['scored_enqueues'],
        scored_characters=status['scored_characters'], artifacts=artifacts))


def launch(stage, jobs):
    active, launched = [], {}
    try:
        for arm, case, cap in jobs:
            case_dir = WORK / stage / arm / case
            case_dir.mkdir(parents=True, exist_ok=True)
            native = case_dir / 'native.json'
            if native.exists():
                raise RuntimeError(f'Refusing to overwrite run {native}')
            packet = case_dir / 'input.txt'
            source = WORK / 'packets' / f'{case}.txt'
            runtime_packet(source, packet, cap, parse_packet(source)['language'], ASSETS)
            argv = [NATIVE, packet, native, '--reader-observe', '--rd-free', *FLAGS[arm]]
            active.append(start_child(argv, case_dir, cap+20))
            launched[case_dir] = (arm, case, cap, native, packet)
    except BaseException:
        for process, *_ in active:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
        wait_children(active)
        raise
    children = wait_children(active)
    results = []
    for directory, (arm, case, cap, native, packet) in launched.items():
        receipt = children[directory]
        row = dict(case=case, arm=arm, case_budget=cap, solver=receipt, packet=pin(packet))
        if receipt['watchdog'] is not None or receipt['returncode'] != 0:
            row.update(error='Solver watchdog or exit error', log=pin(directory / 'log'))
        else:
            grading = child([PYTHON, '-B', __file__, 'summarize', case, arm, str(cap), native],
                            directory / 'grading', 45)
            if grading['watchdog'] is not None or grading['returncode'] != 0:
                row.update(error='Observer or independent grading error', log=pin(directory / 'grading/log'))
            else:
                row.update(load(directory / 'summary.json'))
            row['grader'] = grading
        results.append(row)
    return results


def pilot():
    allowed = load(OUT / 'STAGE2.json')['advance']
    checkpoint('STAGE3_START', eligible=allowed)
    if not allowed:
        checkpoint('STAGE3', status='SKIPPED_BITE_STOP', advance=False, rows=[])
        return False
    rows = launch('rv_pilot', [('combined', c, PILOT) for c in PILOT_CASES])
    baseline = {r['case']: r['nodes_per_second'] for r in load(ARCHIVE/'STAGE2.json')['rows']
                if r['arm'] == 'clamped'}
    for row in rows:
        if 'error' in row:
            continue
        supplied = baseline[row['case']]
        fraction = row['nodes_per_second']/supplied
        trace = row['observer']
        depth1 = trace['depth_one_initial']
        row.update(supplied_nodes_per_second=supplied, rate_fraction=fraction,
                   certificate_pass=row['evaluations'][0]['certificates'] > 0,
                   live_speed_pass=bool(trace['cutoff']) and fraction >= .25,
                   rank_pass=bool(depth1) and 10*depth1['rank'] <= depth1['peers'])
    advances = [r['case'] for r in rows if any(r.get(f) for f in
                ('certificate_pass', 'live_speed_pass', 'rank_pass'))]
    checkpoint('STAGE3', status='COMPLETE', rows=rows, qualifying=advances, advance=bool(advances))
    return bool(advances)


def plan_panel(spare):
    duration = dict.fromkeys(ROWS, PANEL[1])
    dropped = []

    def groups():
        return list(batched(sorted(duration, key=lambda c: -duration[c]), 2))

    def estimate():
        return sum(max(duration[c] for c in group)+125 for group in groups())

    for drop in (REPLANTS, ('shuffled',), ('fi0', 'fi1'), ('null_en0',), ('en0', 'en1')):
        if estimate() <= spare:
            break
        for case in drop:
            duration[case] = PANEL[0]
            dropped.append((case, PANEL[1]))
    # When 1,200-second coverage itself cannot fit, prioritize the controls
    # and the opened plants over the two diagnostic re-plants.
    for case in (*reversed(REPLANTS), 'fi1', 'en1', 'fi0', 'en0', 'shuffled', 'null_en0'):
        if estimate() <= spare:
            break
        if case in duration:
            dropped.append((case, duration.pop(case)))
    return [[('combined', c, duration[c]) for c in group] for group in groups()], dropped


def panel(eligible):
    if not eligible:
        checkpoint('STAGE4_START', eligible=False)
        checkpoint('STAGE4', status='SKIPPED_UPSTREAM_STOP', rows=[], gates={})
        return
    plan, omitted = plan_panel(LIMIT-elapsed()-CLOSE_RESERVE)
    checkpoint('STAGE4_START', eligible=True, plan=plan, omitted=omitted)
    rows = []
    for group in plan:
        if max(s for _, _, s in group)+125 > LIMIT-elapsed()-CLOSE_RESERVE:
            omitted.extend((c, cutoff) for _, c, s in group for cutoff in PANEL if cutoff <= s)
            continue
        rows.extend(launch('rv_panel', group))
        checkpoint('PANEL_PROGRESS', rows=rows, omitted=omitted)
    gates = {}
    for cutoff in PANEL:
        grades = {run['case']: grade for run in rows if 'error' not in run
                  for grade in run['evaluations'] if grade['seconds'] == cutoff}
        passing = [c for c in PLANTS if grades.get(c, {}).get('passes')]
        clean = all(grades.get(c, {}).get('clean_control') for c in CONTROLS)
        gates[str(cutoff)] = dict(passing=passing, controls_clean=clean, passed=len(passing)>=3 and clean)
    ablations = []
    if len(rows) == len(ROWS) and LIMIT-elapsed()-CLOSE_RESERVE > PILOT+125:
        ablations = launch('rv_ablation', [(arm, 'en0', PILOT) for arm in ('prop', 'vote')])
    checkpoint('STAGE4', status='COMPLETE', rows=rows, gates=gates, omitted=omitted, ablations=ablations)


def main():
    setup()
    require_published()
    panel(pilot())


if __name__ == '__main__':
    if sys.argv[1:2] == ['summarize']:
        case, arm, cap, path = sys.argv[2:]
        summarize(case, arm, int(cap), Path(path))
    else:
        main()
