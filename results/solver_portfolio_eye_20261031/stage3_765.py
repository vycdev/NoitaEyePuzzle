print('765_STAGE3_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,time,subprocess
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from harness765 import *
from runtime749 import canonical
from control765 import equivalence_label,LADDER
clock('stage3_runtime_before');start=time.monotonic()
for _ in range(4):calibration()
best=read('BEST.json')['best'];deadline=min(start+4200,read('START.json')['monotonic']+12900)
save("STAGE3_FREEZE.json",dict(best=best,encoding="M6 binary path index and mux",first_class_only=True,source_key_law="unchanged pinned model518",caps=dict(N13=90,equivalence=60,ladder=120,EYE=240),equivalence_inputs=[r["tag"] for r in read("BENCH_INPUTS.json")[:12]]+[753100000,753100001,753100300,753100301],fresh=list(range(753500000,753500006)),code_sha256={p.name:digest(p) for p in D.glob("*.py")},checkpoint=clock("stage3_frozen")))

build=batch([job(749300000,'glucose41',90,mode='build',prefix='n13_set')],'N13_SET',deadline,workers=1);save('N13_SET_BUILD.json',dict(rows=build,reference='753 N13 stalled at clause1721238 with55848 literals and3118999104 list comparisons',discovery_credit=0))
inputs=read('BENCH_INPUTS.json');tags=[r['tag'] for r in inputs[:12]]+[753100000,753100001,753100300,753100301]
rows=batch([job(t,best,60,mode='catalogue',encoding='M6',prefix='equiv') for t in tags],'M6_EQUIV',min(time.monotonic()+900,deadline))
checks=[];fault=False
for r in rows:
 if not r.get('output'):checks.append(dict(tag=r['tag'],complete=False,difference=False,status='NOT_RUN'));continue
 out=read(r['output']);ref=read(f'generated/references/bench{r["tag"]}.json');actual=canonical(out);expected={tuple(v['plaintext']) for v in ref['classes']};got={tuple(v['plaintext']) for v in actual['classes']};difference=not got<=expected or out['complete'] and actual!=ref;fault|=difference;checks.append(dict(tag=r['tag'],complete=out['complete'],difference=bool(difference),classes=len(got),expected=len(expected),identity=actual==ref,status='PASS' if out['complete'] and actual==ref else 'FAILED_CONTROL' if difference else 'UNKNOWN'))
label=equivalence_label(checks);save('M6_EQUIVALENCE.json',dict(label=label,rows=checks,completed=sum(r['complete'] for r in checks),fault=fault,checkpoint=clock('stage3_equivalence_checkpoint')))
clock("stage3_count_helper_before")
with (D/"generated/counts_supervisor.log").open("w") as stream:
 result=subprocess.run([str(WATCH),"counts","900",str(D/"count765.py")],stdin=subprocess.DEVNULL,stdout=stream,stderr=subprocess.STDOUT)
assert result.returncode==0,"Count helper failed; see generated/counts_supervisor.log"
clock("stage3_count_helper_checkpoint")

if fault:
 save('M6_SEARCH_NOT_RUN.json',dict(status='FAILED_CONTROL',reason='M6 catalogue difference'));raise SystemExit(0)
rows=batch([job(t,best,120,encoding='M6',prefix='mux_ladder') for t in LADDER],'M6_LADDER',deadline)
rows=batch([job(t,best,240,encoding='M6',prefix='mux_eye') for t in range(753500000,753500006)],'M6_EYE',deadline)
save('STAGE3.json',dict(checkpoint=clock('stage3_runtime_checkpoint'),elapsed=time.monotonic()-start))
