import faulthandler
faulthandler.enable()
print('ENTRY step806 integrated pre-pilot source controls',flush=True)
import json,time,hashlib,resource
from pathlib import Path
import historical806 as historical
import tape806,tables806,mutants806,report806,validate806
D=Path(__file__).resolve().parent
started=time.monotonic()
assert json.loads((D/'LIFECYCLE.json').read_text())['passed']
records=json.loads((D/'generated'/'preflight'/'records.json').read_text())
g,prob,source=historical.load()
tapes=[]
for f in records:
    if 'constructor_witness' in f:tapes.append(tape806.replay(g['source'],f['p'],f['text'],f['constructor_witness'],True))
    elif 'pre_rejection_witness' in f.get('zero_certificate',{}):tapes.append(tape806.replay(g['source'],f['p'],f['text'],f['zero_certificate']['pre_rejection_witness'],False))
rows,local=tables806.local_tables()
faults,redundant=mutants806.controls(records,local,source)
assert len(faults)==9
count=mutants806.pipeline(records,local,faults+[redundant],D/'generated'/'prepilot_controls')
for label in report806.LABELS:
    final=report806.finalize(json.loads(json.dumps({'label':label,'records':records,'local':local,'claimed':report806.totals(records)})))
    assert validate806.validate(records,report806.parse(report806.render(final)),local['counts'],label)
receipt={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'actual_counts':report806.totals(records),'local':local,'applicable_faults':faults,'redundant':redundant,'report_chains':count,'all_nine_labels':True,'generator_tapes':len(tapes),'generator_draw_calls':sum(tapes),'wall_seconds':time.monotonic()-started,'self_cpu_seconds':resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime,'passed':True}
(D/'PREPILOT_CONTROLS.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt,indent=2),flush=True)
