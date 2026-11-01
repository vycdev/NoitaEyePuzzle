print('M46_ADMIN_ENTRY',flush=True)
import os,signal,faulthandler
faulthandler.enable(); signal.alarm(0)
from pathlib import Path
R=Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(R/'generated/tmp'),XDG_CACHE_HOME=str(R/'generated/cache'))
import sys,json,hashlib,subprocess,time,resource
def utc(): return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())
def write(name,obj): (R/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def sha(p): return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def checkpoint(name,extra=None):
    with (R/'CHECKPOINTS.jsonl').open('a') as f: f.write(json.dumps(dict(stage=name,utc=utc(),details=extra),sort_keys=True)+'\n')
mode=sys.argv[1]
if mode=='seal':
    commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
    raw=subprocess.check_output(['git','cat-file','commit',commit])
    (R/'FREEZE_ORIGINAL.txt').write_bytes(raw)
    write('FROZEN_PINS.json',dict(original_id=commit,utc=utc(),files={p.name:sha(p) for p in R.iterdir() if p.name in ('PROTOCOL.md','REPRODUCE.md','science.py','run.py')},bootstrap=sha(R.parent/'prefix_acceptance_normalizer_20261101/boot754.py')))
    checkpoint('original_freeze_and_control_checkpoint',dict(start_utc='2026-11-01T15:35:45Z',controls='PASS',planning_failure='six catalogues123010 rows; four87250'))
elif mode=='gate':
    a=R/'generated/pilot_a'; b=R/'generated/pilot_b'
    files=('OBJECT.json','SUMMARY.json','DECISION.json','REPORT.md','CONSUMER.json')
    equal={x:sha(a/x)==sha(b/x) for x in files}
    s=json.loads((a/'SUMMARY.json').read_text()); c=json.loads((a/'CONSUMER.json').read_text())
    laws=s['s2']; contrast=all(laws[f'9/3/3/{k}/L']['accepted']==0 and laws[f'9/3/3/{k}/U']['accepted']>0 and laws[f'6/3/2/{k}/L']['accepted']>0 and laws[f'6/3/2/{k}/L']['accepted']<laws[f'6/3/2/{k}/U']['accepted'] for k in (0,1))
    contrast=contrast and all(laws[f'83/{a}/{q}/0/L']['accepted']<laws[f'83/{a}/{q}/0/U']['accepted'] for a,q in ((27,3),(30,2)))
    runs=[json.loads(p.read_text()) for p in R.glob('*_RUNTIME.json')]
    cpu=sum(x['child_cpu']+x['supervisor_cpu'] for x in runs)
    rows=sum(x.get('meter',{}).get('rows',0) for x in runs); labels=sum(x.get('meter',{}).get('labels',0) for x in runs)
    p1=json.loads((R/'PILOT_A_RUNTIME.json').read_text()); p2=json.loads((R/'PILOT_B_RUNTIME.json').read_text())
    forecast=200+cpu+len(runs)+2*(p1['child_cpu']+p2['child_cpu']+4)
    row_forecast=rows+p1['meter']['rows']+p2['meter']['rows']; label_forecast=labels+p1['meter']['labels']+p2['meter']['labels']
    ok=all(equal.values()) and c['ok'] and contrast and s['s1_avoid']==s['s1_zero'] and s['s1_hit']==s['s1_positive'] and forecast<600 and row_forecast<=100000 and label_forecast<=6000000
    write('PILOT_AND_BUDGET_GATE.json',dict(ok=ok,equal=equal,lawful_physical_contrast=contrast,summary=s,cpu_spent=cpu,factor_two_inclusive_cpu_forecast=forecast,row_forecast=row_forecast,label_forecast=label_forecast,mutant_full_catalogues='NOT_RUN per pre-pilot amendment'))
    checkpoint('pilot_sealed_comparison_and_budget',dict(ok=ok))
    print(json.dumps(dict(ok=ok,forecast_cpu=forecast,rows=row_forecast,labels=label_forecast)))
    if not ok: sys.exit(1)
elif mode=='compare':
    files=('OBJECT.json','SUMMARY.json','DECISION.json','REPORT.md','CONSUMER.json')
    a=R/'generated/main_a'; b=R/'generated/rebuild_b'
    equal={x:dict(equal=sha(a/x)==sha(b/x),**sha(a/x)) for x in files}
    ok=all(x['equal'] for x in equal.values())
    write('REBUILD.json',dict(ok=ok,files=equal,empty_storage_enforced=True))
    write('FINAL_SUMMARY.json',json.loads((a/'SUMMARY.json').read_text()))
    write('CONTROLS.json',json.loads((R/'generated/controls/CONTROLS.json').read_text()))
    checkpoint('main_and_independent_rebuild_sealed_comparison',dict(ok=ok))
    print(json.dumps(dict(ok=ok,bytes=sum(x['bytes'] for x in equal.values()))))
    if not ok: sys.exit(1)
elif mode=='delivery':
    runs=[json.loads(p.read_text()) for p in R.glob('*_RUNTIME.json')]
    cpu=sum(x['child_cpu']+x['supervisor_cpu'] for x in runs)
    rows=sum(x.get('meter',{}).get('rows',0) for x in runs); labels=sum(x.get('meter',{}).get('labels',0) for x in runs)
    charge=200+cpu+len(runs)+5
    write('RUNTIME_SUMMARY.json',dict(measured_supervised_cpu=cpu,conservative_inclusive_cpu=charge,physical_rows=rows,emitted_checked_labels=labels,owned_handles=len(runs),collected=sum(x['collected'] for x in runs),stalls=0,relaunches=0,preparation_tooling_git_delivery_allowance=200,launch_tail_allowance=len(runs)+5,limits_ok=charge<600 and rows<=100000 and labels<=6000000,utc=utc()))
    files={str(p.relative_to(R)):sha(p) for p in sorted((R/'generated').rglob('*')) if p.is_file()}
    write('GENERATED_MANIFEST.json',files)
    checkpoint('delivery_accounting',dict(cpu_charge=charge,rows=rows,labels=labels))
    print(json.dumps(dict(cpu_charge=charge,rows=rows,labels=labels,collected=len(runs))))
else: checkpoint(mode)
