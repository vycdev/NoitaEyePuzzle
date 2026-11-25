"""Recount frozen grades from receipts without opening any Eye glyph source."""

import sys

from ft1578_runtime import pin, read, verify
from rr1769_run import OUT, pushed, record


def counted_upper(query, bank):
    same, total = query
    return 1 + sum(n > 0 and k * total >= same * n for k, n in bank)


def audit():
    protocol = read(OUT / 'PROTOCOL.json')
    pilot = read(OUT / 'STAGE2.json')
    assert pilot['freeze_commit'] == pushed()
    verify(pilot['raw_scores'])
    scores = read(OUT / 'SCORES.json')
    assert set(scores) == {'reference', 'pilot'}
    windows = protocol['windows']
    nulls = [cell for cell in protocol['cells'] if cell.split('/')[1] in ('GENERIC', 'C0nd')]
    positives = sorted(set(protocol['cells']) - set(nulls))
    for cohort, n in [('reference', protocol['reference_per_cell']),
                      ('pilot', protocol['pilot_per_cell'])]:
        assert set(scores[cohort]) == set(protocol['cells'])
        for cases in scores[cohort].values():
            assert len(cases) == n and all(len(case) == len(windows) for case in cases)
            for row in cases:
                assert all(0 <= same <= total for same, total in row)
                for (same, total), (later_same, later_total) in zip(row, row[1:]):
                    assert 0 <= later_same - same <= later_total - total
    denominator = 1 + protocol['reference_per_cell']
    gate_passes = []
    for j, T in enumerate(windows):
        null_lists = [[row[j] for row in scores['reference'][cell]] for cell in nulls]
        calls = {}
        for cell, cases in scores['pilot'].items():
            calls[cell] = [case[j][1] > 0 and
                           20 * len(windows) * max(counted_upper(case[j], bank)
                                                   for bank in null_lists) <= denominator
                           for case in cases]
        grade = pilot['grades'][str(T)]
        assert calls == grade['calls']
        totals = {cell: sum(flags) for cell, flags in calls.items()}
        assert totals == grade['detections']
        assert grade['pilot_undefined'] == {
            cell: sum(case[j][1] == 0 for case in cases)
            for cell, cases in scores['pilot'].items()}
        passed = min(totals[cell] for cell in positives) >= 8 and max(
            totals[cell] for cell in nulls) <= 1
        assert passed == grade['passed']
        if passed:
            gate_passes.append(T)
    assert gate_passes == pilot['passing_T']
    assert pilot['chosen_T'] == min(gate_passes, default=None)
    assert pilot['status'] == ('PASS' if gate_passes else 'NO_NEAR_RESET_VERDICT')
    assert pilot['eye_reads'] == pilot['solver_runs'] == 0
    print('Verified', len(windows) * pilot['pilot_packets'], 'frozen pilot flags.')
    if '--record' in sys.argv:
        record('PILOT_AUDIT', status='PASS', eye_source_reads=0, raw_scores=pin(OUT / 'SCORES.json'),
               checked_flags=len(windows) * pilot['pilot_packets'], passing_T=gate_passes)


if __name__ == '__main__':
    audit()
