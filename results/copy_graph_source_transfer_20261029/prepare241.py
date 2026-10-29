from common241 import *
clock('stage1_before_input_authentication')
old=ROOT/'results/copy_fraction_estimator_20261029'
a=read('ACCESS.json');a['read_exact']=sorted(set(a['read_exact']+[str(old/x) for x in ('ACCESS.json','INPUTS.json','SELECTION.json','theory.md','REPRODUCE.md','worker224.cjs','detector224.cjs')]+[str(ROOT/'notes/COPY_FRACTION_ESTIMATOR_20261029.md')]))
save('ACCESS.json',a)
prior=json.loads((old/'INPUTS.json').read_text());pinned=[]
for q in prior['files']:
    actual=pin(q['path']);assert actual['bytes']==q['bytes'] and actual['sha256']==q['sha256'],q['path'];pinned.append(actual)
manifest='/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/GENERATED_MANIFEST.json'
m=json.loads(Path(manifest).read_text());library=prior['original_library'];assert next(q for q in m['files'] if q['path']==library['path'])==library
pinned.append(pin(manifest));save('INPUTS.json',dict(status='PASS',files=pinned,authenticated_producer_manifest=pin(manifest),library=library,dependency_inventory='All source/provider dependency bytes authenticated against224 pins; producer manifest authenticates original library',provider_reuse=True,old_numerical_exposure=read('EXPOSURE.json')))
clock('stage1_input_authentication_checkpoint_PASS')
