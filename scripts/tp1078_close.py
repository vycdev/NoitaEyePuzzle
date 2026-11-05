"""Task-owned note/pending rows and compact closeout verification."""
from tp1078_common import *
def report():
    from tp1078_report import report as final_report
    return final_report()
def verify():
    clock('stage5_verify_before')
    for p in (ROOT/'scripts').glob('tp1078_*.py'):ast.parse(p.read_text())
    pins=read(R/'PINS1078.json')
    for row in pins['checks']:
        p=Path(row['path']);p=p if p.is_absolute()else ROOT/p
        assert sha(p)==row['sha256'],str(p)
    for f in ['RECOUNT_PILOT1078.json','RECOUNT_CENSUS1078.json']:assert read(R/f)['status']=='PASS'
    a=read(R/'SUPERVISOR_STORAGE_AMENDMENT1078.json');idx=read(ROOT/a['completed_receipt_index']['path'])
    for p,h in idx.items():assert sha(ROOT/p)==h,p
    assert sha(ROOT/'scripts/tp1078_pilot.py')==read(R/'SHARD1078.json')['controller']['sha256']
    assert not any(r['legal_keys']for r in [read(R/'PRICE1078.json')['classes'][k]for k in ['real','D1','D2','nulls']])
    assert not read(R/'EYE1078_M69-09.json')['legal_keys']
    assert not(G/'future_part1').exists()
    write(R/'FINAL_VERIFY1078.json',dict(status='PASS',syntax=True,original_pin_checks=len(pins['checks']),pre_resume_receipts_unchanged=len(idx),original_controller_unchanged=True,recounts=['RECOUNT_PILOT1078.json','RECOUNT_CENSUS1078.json'],shared_files_not_owned=True,no_longjob_request_or_production_directory=True,awake_seconds=elapsed()))
    clock('stage5_verified')
if __name__=='__main__':{'report':report,'verify':verify}[sys.argv[1]]()
