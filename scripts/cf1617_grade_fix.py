"""Attach the supplied readers when adapting a worker witness to the F grader."""
import cf1617_run as benchmark
from cf1617_runtime import OUT, ROOT, checkpoint, pin
from fm1577_common import read
from gp1581_grade import grade_plant


def fixed_reader_grade(packet, planted, key, text, known):
    readers = packet['sites']
    assert key.get('sites', readers) == readers
    return grade_plant(packet, planted, key | {'sites': readers}, text, known)


if __name__ == '__main__':
    provisional = read(OUT / 'PILOT.json')
    assert provisional['status'] == 'PILOT_WEAK'
    assert any(row['grade'] and not row['grade']['legal_key'] and row['ending_replayed_messages'] == 9
               for row in provisional['rows'])
    checkpoint('GRADE_REPLAY', status='EVALUATOR_SCHEMA_CORRECTED',
               adapter=pin(ROOT / 'scripts/cf1617_grade_fix.py'),
               original_freeze=pin(OUT / 'FREEZE.json'),
               original_pilot_start=read(OUT / 'PILOT_START.json'),
               original_rows=[{k: row[k] for k in ('arm', 'qualifies', 'grade', 'ending')}
                              for row in provisional['rows']],
               correction='Use the packet’s supplied fixed readers when worker witness omits sites',
               unchanged=('prefix inputs and workers', 'ending and C1 selection', 'grade thresholds'))
    benchmark.grade_plant = fixed_reader_grade
    if benchmark.pilot():
        benchmark.paired()
    else:
        checkpoint('PAIRED', status='NOT_RUN_PILOT_WEAK', rows=[], shuffles=[])
