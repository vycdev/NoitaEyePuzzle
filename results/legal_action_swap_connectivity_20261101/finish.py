"""Administrative final collection/manifest closure. No scientific imports.

Reads only compact own receipts and the two not-yet-manifested delivery logs.
No bulk report reread, parser pass or scientific constructor.
"""
import sys,signal,faulthandler,json,hashlib
from pathlib import Path
from datetime import datetime,timezone
signal.alarm(0)
for timer in [signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF]:
    signal.setitimer(timer,0)
faulthandler.enable()
print('ENTRY862_FINISH',flush=True)
root=Path(__file__).resolve().parent
repo=root.parents[1]
runtime=[json.loads(x) for x in (root/'RUNTIME.jsonl').read_text().splitlines()]
assert len(runtime)==15 and all(x['collected'] for x in runtime)
assert [x['stage'] for x in runtime if not x['pass']]==['static','static2']
assert all(x['pass'] for x in runtime if x['stage'] not in ['static','static2'])
manifest=json.loads((root/'GENERATED_MANIFEST.json').read_text())
known={x['path'] for x in manifest['files']}
for name in ['delivery.stdout','delivery.stderr']:
    path=root/'generated'/'logs'/name
    relative=str(path.relative_to(repo))
    if relative not in known:
        raw=path.read_bytes()
        manifest['files'].append({'path':relative,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
manifest['files'].sort(key=lambda x:x['path'])
manifest['bytes']=sum(x['bytes'] for x in manifest['files'])
manifest['scope']='all original generated evidence, including final collected delivery stdout/stderr; no reproduction outputs'
manifest['utc']=datetime.now(timezone.utc).isoformat().replace('+00:00','Z')
(root/'GENERATED_MANIFEST.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
result={'utc':manifest['utc'],'supervised_children':len(runtime),'collected':len(runtime),
    'measured_child_CPU_seconds':sum(x['measured_child_cpu'] for x in runtime),
    'measured_supervisor_CPU_seconds':sum(x['supervisor_cpu'] for x in runtime),
    'conservative_inclusive_CPU_seconds':690,'frozen_whole_task_CPU_ceiling':1200,
    'failed_draft_static_attempts':['static','static2'],'failed_required_scientific_gates':[],
    'required_unrun_stages':[],'unused_equivalents':8,
    'generated_files':len(manifest['files']),'generated_bytes':manifest['bytes'],
    'finish_process':'directly awaited administrative invocation; no children',
    'helpers_remaining':0,'research_complete':True,
    'note':'450 fixed pooled CPU seconds plus six full40second allowances; no observed-cost refunds'}
(root/'DELIVERY_SNAPSHOT.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
print(json.dumps(result,sort_keys=True),flush=True)
