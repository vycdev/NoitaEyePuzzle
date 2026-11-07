"""Repeat mandatory dummies after eliminating Popen's implicit reap race."""
from af1162_common import *
clock('stage2_monitor_wait4_recheck_start')
rows=[]
for kind,cap,want in [('small',10,None),('large',12,'MEMORY'),('sleep',3,'TIME')]:
    run=child('scripts/af1162_dummy.py',[kind],cap,'preflight_wait4_'+kind,memory=1024**3)
    rr=run['monitor_receipt'];assert rr['reason']==want and rr['reaped']
    assert rr['wait4_ru_maxrss_bytes'] is not None
    if kind=='small':assert rr['returncode']==0 and rr['wait4_ru_maxrss_bytes']>=200*1024**2
    rows.append(dict(kind=kind,status='PASS',child=run))
write(R/'MONITOR_WAIT4_RECHECK1162.json',dict(status='PASS',rows=rows,code=pin(ROOT/'scripts/af1162_limit.py'),change='Popen.kill can internally poll/reap. SendSIGKILLdirectly to tracked ownchildPID and let wait4 be the sole reaper; thresholds, cadence, fallback and solver budgets unchanged.',earlier_calls='All completed earlier calls already have wait4ru_maxrss; no receipt lost and no scientific result changed. Active earlier supervisor retains its original loaded code until normal exit.'))
clock('stage2_monitor_wait4_recheck_complete')
