"""Serial scientific entry; only stdlib, owned outputs, no descendant creation."""
import os
import sys
import signal
import faulthandler
from pathlib import Path
signal.alarm(0)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
faulthandler.enable()
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'): os.environ[name]='1'
for p in ('generated/tmp','generated/cache'): (D/p).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
print('ENTRY849',flush=True)
mode=sys.argv[1]
if mode=='probe':
    signal.signal(signal.SIGTERM,lambda *_:sys.exit(130))
    print('PROBE_READY849',flush=True)
    signal.pause()
    sys.exit(99)
from domain849 import Meter,canonical,catalogue
from pipeline849 import pipeline,seal
meter=Meter()
if mode=='controls':
    from controls849 import run
    receipts,payload=run(meter)
    seal(D/'generated/controls',payload)
    cost_ok=(meter.c['source_occurrences']<=5000 and meter.c['label_charges']<=500000 and meter.c['physical_visits']<=3000)
    result=dict(ok=all(r['ok'] for r in receipts) and cost_ok,cost_gate=cost_ok,routes=receipts,meter=dict(meter.c))
    (D/'CONTROLS.json').write_text(canonical(result)+'\n')
    if not result['ok']: sys.exit(2)
else:
    if mode in ('pilot_b','main_b'):
        import engine_b849 as engine
    else:
        import engine_a849 as engine
    mutation={'minimum':'minimum','shift':'shift'}.get(mode,'lawful')
    payload,final=pipeline(catalogue(),engine,meter,mutation)
    byte_ok=(len(payload['REPORT.md'].encode('utf8'))<=2*1024*1024 and sum(len(v.encode('utf8')) for v in payload.values())<=6*1024*1024)
    manifest=seal(D/'generated'/mode,payload)
    s=final['summary']
    common=(final['integrity_ok'] and s['base_rows']==648 and s['rows']==660 and s['bodies']==672 and s['events']==1862 and s['epsilon']==30)
    if mutation=='lawful':
        ok=(common and final['decision']['verdict']=='PASS' and s['bad_rows']==0 and s['global_doubles']==0 and s['native_coverage_words']==6 and s['native_coverage_failures']==0 and s['shared_palette_N4']==4 and s['multi_letter_voices_N4']==2)
    else:
        ok=(common and final['decision']['verdict']=='FAIL' and s['bad_base']>0 and s['rule']>0 and s['unchanged_rows']>=24
            and (s['double']>0 if mutation=='minimum' else s['source']>0))
    costs=(meter.c['source_occurrences']<=11400 and meter.c['label_charges']<=550000 and meter.c['physical_visits']<=2100)
    result=dict(ok=bool(ok and costs and byte_ok),physical_gate=bool(ok),cost_gate=bool(costs),byte_gate=byte_ok,result=final,meter=dict(meter.c),sealed=manifest)
    (D/(mode.upper()+'.json')).write_text(canonical(result)+'\n')
    if not result['ok']: sys.exit(2)
print('COMPLETE849',flush=True)
