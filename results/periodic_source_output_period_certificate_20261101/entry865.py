"""Awaited single child entry, owned CPU limit, durable failed-stage charge."""
import faulthandler, hashlib, json, os, resource, signal, sys, time, traceback
from datetime import datetime, timezone
from pathlib import Path
faulthandler.enable()
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
for key in list(os.environ):
    if key.startswith('OWN'): os.environ.pop(key)
print('ENTRY865',os.getpid(),datetime.now(timezone.utc).isoformat(),flush=True)
import common865 as S
import pipeline865 as P
stage=sys.argv[1]; result=None; failure=None; started=time.process_time()
resource.setrlimit(resource.RLIMIT_CPU,(80 if stage in ('pilotA','pilotB','M1','M2','mainA','mainB') else 180,190))
try:
    if stage=='static': result=P.precheck()
    elif stage=='controls': result=P.controls()
    elif stage in ('pilotA','mainA'): result=P.catalogue(stage,'A','ORIGINAL')
    elif stage in ('pilotB','mainB'):
        if stage=='mainB': assert (S.ROOT/'mainA_SEAL.json').exists() and not (S.GENERATED/'mainB').exists()
        result=P.catalogue(stage,'B','ORIGINAL')
    elif stage in ('M1','M2'): result=P.catalogue(stage,'A',stage)
    elif stage=='forecast': result=P.effect_forecast()
    elif stage=='compare':
        result=P.compare_pair('mainA','mainB')
    elif stage=='delivery':
        from delivery865 import deliver
        result=deliver()
    else: raise ValueError(stage)
except BaseException as exc:
    failure=dict(type=type(exc).__name__,message=str(exc),traceback=traceback.format_exc())
finally:
    meter=dict(stage=stage,utc=datetime.now(timezone.utc).isoformat(),cpu=time.process_time()-started,
        success=failure is None,failed_full_allowance=S.UNIT if stage in ('pilotA','pilotB','M1','M2','mainA','mainB') else S.FIXED,
        failure=failure)
    (S.ROOT/(stage+'_METER.json')).write_bytes(S.canon(meter))
    if result is not None and not stage.endswith(('A','B')) and stage not in ('M1','M2'):
        (S.ROOT/(stage.upper()+'.json')).write_bytes(S.canon(result))
if failure:
    print(json.dumps(failure),file=sys.stderr,flush=True); sys.exit(1)
print(json.dumps(dict(stage=stage,result='PASS',cpu=meter['cpu'])),flush=True)
