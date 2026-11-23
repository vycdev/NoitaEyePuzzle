"""Run the conditional Finnish practice and derived English timing stages."""
import os
import resource
import signal

from cb1654_run import (CAPS, CROP33, DISPATCH_CAP, FI, OLD, OUT, ROOT, WORK, arm, begin,
                        checkpoint, child, finish, grade, sealed, validated_panel, verify)
from fm1577_common import awake, read
from gp1581_runtime import pin

ARCHIVE = ROOT/'results/freshgate960_1605_20261122'
SOURCE = ROOT/'results/near_class_replication_20261025/generated/sources/pg11940.txt'


def freeze_finnish():
    begin('FI_FREEZE')
    prev = read(OLD/'FREEZE.json')
    sources = read(ARCHIVE/'SOURCES.json')['books']
    disjoint = {sources['EN0']['id'], sources['FI1']['id']}
    assert prev['language_source']['id'] == sources['EN0']['id']
    assert sources['FI1']['title'] == 'Punajuova'
    assert 'PG:11940' not in disjoint
    checkpoint('FI_FREEZE', 'FROZEN', title='Seitsemän veljestä', author='Aleksis Kivi',
               edition='PG:11940', source=pin(SOURCE), excluded_step1649_works=sorted(disjoint),
               source_roster=pin(ARCHIVE/'SOURCES.json'), detector=verify(prev['detector']),
               inputs=[pin(ROOT/path) for path in (
                   'results/eyegeom_1279_20261110/EYE_GEOMETRY.json',
                   'results/editcells_1267_20261110/REPAIRED_CONTRACT.json',
                   'results/tiecore_1310_20261111/EYE_S3.json',
                   'results/freemove29_1577_20261122/STAGE0.json')],
               files=[pin(ROOT/'scripts'/name) for name in (
                   'cb1654_generate.py', 'cb1654_follow.py', 'ls1649_run.py', 'gp1581_pack.py',
                   'gp1581_runtime.py', 'fm1577_common.py', 'cr1413_prepare.py', 'cr1413_common.py',
                   'eg1279_common.py', 'eg1279_priors.py', 'eg1279_generator.py', 'cf1583_worker.py')])
    return OUT/'FI_FREEZE.json'


def panel():
    begin('STAGE3')
    en = read(OUT/'GRADE_EN31.json')
    spent = en['timed_dispatch_seconds']
    if en['status'] != 'READ':
        checkpoint('STAGE3', 'UNATTEMPTED_ENGLISH_TRIGGER', finnish='UNGENERATED',
                   shuffle='UNATTEMPTED', timing33='UNATTEMPTED', timed_dispatch_seconds=spent)
        return
    frozen = read(OUT/'FREEZE.json')
    for spec in frozen['files']+frozen['assets']['fi']:
        verify(spec)
    plan = freeze_finnish()
    begin('FI_GENERATION', cap_seconds=120)
    run, data, _ = child('fi_generation', 'cb1654_generate.py', min(finish(), awake()+120), plan)
    checkpoint('FI_GENERATION', run['status'], run=run, details=data)
    if run['status'] != 'PASS':
        checkpoint('STAGE3', 'GENERATION_BLOCKED', finnish='UNATTEMPTED',
                   shuffle='UNATTEMPTED', timing33='UNATTEMPTED', timed_dispatch_seconds=spent)
        return
    plant, null, pins = validated_panel(FI, WORK/'inputs', data)
    checkpoint('FI_INPUTS', 'VERIFIED', inputs=pins)
    fi = grade('fi31', plant, null, data['answer_commitment'], 'fi', spent)
    spent = fi['timed_dispatch_seconds']

    begin('EN33_DECISION')
    both = fi['status'] == 'READ' and fi['shuffle_status'] == en['shuffle_status'] == 'COMPLETED_SILENT'
    remaining = finish()-awake()
    if both and remaining > 3000 and DISPATCH_CAP-spent >= CAPS['en33']+1:
        assert ROOT/verify(frozen['crop33'])['path'] == CROP33
        crop = read(CROP33)
        assert crop['n'] == 33 and sum(map(len, crop['crib'])) == 899
        result, _, _ = arm('en33', {'crop': CROP33}, 'en', spent, prefix_only=True)
        spent += result['awake_seconds']
        sealed('EN33_SEAL', diagnostic=result)
        timing = result['status']
    else:
        timing = 'UNATTEMPTED'
    checkpoint('STAGE3', 'MEASURED', finnish=fi, timing33=timing,
               both_read_with_silent_shuffles=both, diagnostic_remaining_awake_seconds=remaining,
               timed_dispatch_seconds=spent)


if __name__ == '__main__':
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))

    def terminate(signum, _frame):
        raise SystemExit(128+signum)

    for signum in (signal.SIGTERM, signal.SIGINT):
        signal.signal(signum, terminate)
    panel()
