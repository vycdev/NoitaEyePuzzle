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
if mode=='pins_delivery':
    p=R/'FROZEN_PINS.json'; obj=json.loads(p.read_text())
    commit='cc681a6bbd94ed3b3a627817b545db90d9b95541'
    (R/'FREEZE_AMENDMENT.txt').write_bytes(subprocess.check_output(['git','cat-file','commit',commit]))
    obj['original_commit_utc']='2026-11-01T15:44:37Z'
    obj['binding_budget_reseal_id']=commit; obj['binding_budget_reseal_utc']='2026-11-01T15:46:32Z'
    obj['binding_budget_amendment']=sha(R/'PREPILOT_BUDGET_AMENDMENT.md')
    obj['frozen_scientific_files_unchanged']=all(sha(R/name)==value for name,value in obj['files'].items())
    obj['bootstrap_unchanged']=sha(R.parent/'prefix_acceptance_normalizer_20261101/boot754.py')==obj['bootstrap']
    write('FROZEN_PINS.json',obj)
    print(json.dumps(dict(science_unchanged=obj['frozen_scientific_files_unchanged'],bootstrap_unchanged=obj['bootstrap_unchanged'])))
elif mode=='seal':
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
elif mode=='diagnose':
    a=R/'generated/pilot_a'; b=R/'generated/pilot_b'
    files=('OBJECT.json','SUMMARY.json','DECISION.json','REPORT.md','CONSUMER.json')
    equal={x:dict(equal=sha(a/x)==sha(b/x),**sha(a/x)) for x in files}
    obj=json.loads((a/'OBJECT.json').read_text()); doubles=[]; partitions={}; mismatches=[]
    labels=0
    for row in obj['rows']:
        labels+=3*len(row['w'])
        if row['screen']!=2 or row['kind']!='base': continue
        sites=[i for i in range(len(row['w'])-1) if row['w'][i]==row['w'][i+1]]
        if sites: doubles.append(dict(id=row['id'],n=row['n'],a=row['a'],q=row['q'],law=row['law'],k=row['k'],source=row['s'],wire=row['w'],sites=sites))
        key=(row['n'],row['a'],row['q'],row['k'],tuple(row['s']))
        part=tuple(x!=y for x,y in zip(row['w'],row['w'][1:]))
        if key in partitions and partitions[key]!=part: mismatches.append(row['id'])
        partitions[key]=part
    write('PILOT_FAILURE_REBUILD.json',dict(byte_equal=all(x['equal'] for x in equal.values()),files=equal,doubles=doubles,matched_adjacent_partition_mismatches=mismatches,diagnostic_rows=len(obj['rows']),diagnostic_checked_label_charge=labels,main='NOT_RUN',main_rebuild='NOT_RUN',blocker='Frozen required full-domain pilot fails no-doubles; task forbids post-pilot scientific repair; dependent science stopped.'))
    write('FINAL_SUMMARY.json',json.loads((a/'SUMMARY.json').read_text()))
    write('CONTROLS.json',json.loads((R/'generated/controls/CONTROLS.json').read_text()))
    write('STOP.json',dict(status='USEFUL_PARTIAL_REQUIRED_PILOT_STOP',utc=utc(),cadence='DO_NOT_RENEW',post_pilot_scientific_repairs=0,main_runs=0,independent_pilot_failure_rebuild=True))
    checkpoint('pilot_failure_and_independent_diagnostic_rebuild',dict(doubles=len(doubles),partition_mismatches=len(mismatches)))
    print(json.dumps(dict(equal=all(x['equal'] for x in equal.values()),doubles=len(doubles),partition_mismatches=len(mismatches),diagnostic_rows=len(obj['rows']),labels=labels)))
elif mode=='delivery':
    runs=[json.loads(p.read_text()) for p in R.glob('*_RUNTIME.json')]
    cpu=sum(x['child_cpu']+x['supervisor_cpu'] for x in runs)
    # Failed full pilots sealed all streams before raising, but the frozen worker
    # writes METER only on normal exit. Charge their exact full-route body count
    # and a separately proved generous one-million-label bound, without rerunning.
    rows=sum(x.get('meter',{}).get('rows',17880 if x['mode']=='full' else 0) for x in runs)
    labels=sum(x.get('meter',{}).get('labels',1000000 if x['mode']=='full' else 0) for x in runs)
    diag=json.loads((R/'PILOT_FAILURE_REBUILD.json').read_text()) if (R/'PILOT_FAILURE_REBUILD.json').exists() else {}
    rows+=diag.get('diagnostic_rows',0); labels+=diag.get('diagnostic_checked_label_charge',0)
    charge=200+cpu+len(runs)+5
    write('RUNTIME_SUMMARY.json',dict(measured_supervised_cpu=cpu,conservative_inclusive_cpu=charge,physical_rows=rows,emitted_checked_labels=labels,owned_handles=len(runs),collected=sum(x['collected'] for x in runs),stalls=0,relaunches=0,preparation_tooling_git_delivery_allowance=200,launch_tail_allowance=len(runs)+5,limits_ok=charge<600 and rows<=100000 and labels<=6000000,utc=utc()))
    files={str(p.relative_to(R)):sha(p) for p in sorted((R/'generated').rglob('*')) if p.is_file()}
    write('GENERATED_MANIFEST.json',files)
    checkpoint('delivery_accounting',dict(cpu_charge=charge,rows=rows,labels=labels))
    print(json.dumps(dict(cpu_charge=charge,rows=rows,labels=labels,collected=len(runs))))
else: checkpoint(mode)
