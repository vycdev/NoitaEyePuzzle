"""Check clock eligibility using the published repaired window coordinates."""

import argparse
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import time


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'results/windowimply_2013_20261128'
OUT = ROOT / 'results/fixsize_2041_20261128'


def census(layout, expected_pairs):
    lengths = layout['lengths']
    forks = {(i, j): f for i, j, f in layout['opening_pairs']}
    assert set(forks) == set(combinations(range(len(lengths)), 2))
    assert len(forks) == len(layout['opening_pairs']) == 36
    windows, unique_pairs, eligible = [], set(), set()
    for window, (i, s, j, t, width) in enumerate(layout['windows'], 1):
        fork = forks[i, j]
        assert 0 <= fork < min(lengths[i], lengths[j])
        assert 0 <= s < s + width <= lengths[i] and 0 <= t < t + width <= lengths[j]
        pairs = {(i, s + offset, j, t + offset) for offset in range(width)}
        unique_pairs.update(pairs)
        eligible.update(pair for pair in pairs if pair[1] == pair[3] and pair[1] > fork)
        windows.append(dict(window=window, bodies=[i, j], fork=fork, width=width,
                            starts=[s, t], clocks_since_fork=[s - fork, t - fork],
                            clock_offset=t - s))
    assert len(windows) == 18 and len(unique_pairs) == expected_pairs == 246
    post_fork = [p for p in unique_pairs if min(p[1], p[3]) > forks[p[0], p[2]]]
    offsets = Counter(t - s for _, s, _, t in post_fork)
    equal_windows = [w['window'] for w in windows if w['clock_offset'] == 0
                     and w['clocks_since_fork'][0] + w['width'] > 1]
    assert len(eligible) == offsets[0]
    return dict(windows=windows, window_occurrences=sum(w['width'] for w in windows),
                unique_pairs=len(unique_pairs), post_fork_pairs=len(post_fork),
                offset_counts=dict(sorted(offsets.items())), equal_clock_windows=equal_windows,
                equal_clock_pairs=sorted(eligible),
                equal_phase_pairs=sum(count for delta, count in offsets.items() if delta % layout['n'] == 0))


def awake_clock():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record', action='store_true', help='Write the task checkpoint once.')
    args = parser.parse_args()
    cpu_start = time.process_time()
    if args.record:
        start = json.loads((OUT / 'START.json').read_text())
        before = awake_clock() - start['uptime_at_start']
        assert 0 <= before < min(start['stage0_awake_limit_s'], start['hard_awake_limit_s'])
    pins, receipts = {}, {}
    for filename in ('STAGE0.json', 'FREEZE.json'):
        path = SOURCE / filename
        payload = path.read_bytes()
        receipts[filename] = json.loads(payload)
        pins[str(path.relative_to(ROOT))] = sha256(payload).hexdigest()
    intake, freeze = receipts['STAGE0.json'], receipts['FREEZE.json']
    assert intake['layout'] == freeze['layout']
    report = census(freeze['layout'], intake['unique_aligned_pairs'])
    report.update(source_sha256=pins, eye_glyph_reads=0)
    if args.record:
        assert not report['equal_clock_pairs'], 'Eligible windows require a practice pilot.'
        after = awake_clock() - start['uptime_at_start']
        assert after < min(start['stage0_awake_limit_s'], start['hard_awake_limit_s'])
        report.update(status='STOP_NO_EQUAL_CLOCK_WINDOWS', stage0_check_awake_s=round(before, 3),
                      checkpoint_awake_s=round(after, 3), utc=datetime.now(timezone.utc).isoformat(),
                      census_cpu_s=round(time.process_time() - cpu_start, 6),
                      stage1='SKIPPED_NO_ELIGIBLE_GEOMETRY', gate_p='NOT_RUN',
                      stage3='SKIPPED_GATE_P_NOT_RUN')
        with (OUT / 'STAGE0.json').open('x') as stream:
            json.dump(report, stream, indent=2)
            stream.write('\n')
    else:
        print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
