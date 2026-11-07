"""Repeat mandatory dummies after eliminating Popen's implicit reap race."""
from af1162_common import *
clock('stage2_monitor_wait4_recheck_start')
rows=[]
label=os.environ.get('AF1162_RECHECK_LABEL','wait4')
for kind,cap,want in [('small',10,None),('large',12,'MEMORY'),('sleep',3,'TIME')]:
    run=child('scripts/af1162_dummy.py',[kind],cap,'preflight_'+label+'_'+kind,memory=1024**3)
    rr=run['monitor_receipt'];assert rr['reason']==want and rr['reaped']
    assert rr['wait4_ru_maxrss_bytes'] is not None
    if kind=='small':assert rr['returncode']==0 and rr['wait4_ru_maxrss_bytes']>=200*1024**2
    rows.append(dict(kind=kind,status='PASS',child=run))
write(R/('MONITOR_'+label.upper()+'_RECHECK1162.json'),dict(status='PASS',rows=rows,code=pin(ROOT/'scripts/af1162_limit.py'),change='TrackedownPID directSIGKILL/wait4sole reaper; self-reportalarm only in fallbackmode and disarmed on shutdown. Thresholds,cadenceandbudgets unchanged.',earlier_calls='Earliercalls retained. Any SIGALRMexecutionfault is CAPPEDandreplayed,notwrongverdict.'))
clock('stage2_monitor_wait4_recheck_complete')
