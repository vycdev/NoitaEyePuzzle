from base670 import *
clock('analysis_freeze_before')
assert all(load(D/n)['status']=='PASS' for n in ('CONTROLS.json','SENSITIVITY.json','SERIALIZED_MUTANTS.json'))
files=sorted(D.glob('*.py'))+sorted(D.glob('*.cjs'))+[D/'protocol670.json',D/'SELECTION.json']+[p for p in sorted((G/'factory').rglob('*')) if p.is_file()]
save('ANALYSIS_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in files],before_exposed_pilot=True,production_counter_imports='Only own modules plus NumPy/SciPy; factory unused legacy measurement suppressed.'))
clock('analysis_freeze_checkpoint')
