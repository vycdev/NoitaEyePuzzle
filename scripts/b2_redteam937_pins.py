from b2_redteam937_common import *
t=time.monotonic();stage('0_START')
freeze=read(ROOT/D918/'GATE_FREEZE.json');names=set(freeze['files'])|{str(D918/'GATE.md'),str(D918/'GATE_FREEZE.json')}
extra=['scripts/b2_eye_a27_longjob.py','scripts/b2_gate_collect928.py','scripts/b2_support928.py','results/b2_eye_job_20261102/EYE_RUN.md','results/b2_eye_job_20261102/BUILD_FREEZE.json','results/b2_eye_job_20261102/REQUEST_PAYLOAD.json']
rows=[]
for n in sorted(names|set(extra)):
 h=sha(ROOT/n);p=JOB/n;other=sha(p) if p.exists() else None
 if n in names:assert other==h,('JOB_PIN_MISMATCH',n)
 rows.append(dict(path=n,sha256=h,job_sha256=other,byte_identical=(h==other) if other else None))
build=read(ROOT/'results/b2_eye_job_20261102/BUILD_FREEZE.json')
for n,h in build['files'].items():assert sha(ROOT/n)==h,('928_BUILD_PIN',n)
e=provision();e.initialize()
pilot=ROOT/D918/'generated/pilot';inp=read(pilot/'inputs/00_PLANT.json');truth=read(pilot/'sealed_truth/00_PLANT.json')
task=dict(chunk=0,input=str(pilot/'inputs/00_PLANT.json'),input_sha256=sha(pilot/'inputs/00_PLANT.json'),fixed=inp['supplied']+[-1]*4)
out=e.chunk(task)
assert out['best']['key']==truth['key'] and out['best']['plaintext']==truth['plaintext']
write(G/'pilot_replay_output.json',out)
write(R/'PILOT_REPLAY.json',dict(exact_key=True,correct=1027,characters=1027,key=out['best']['key'],accepted_count=out['accepted_count'],tested_words=out['tested_words'],output_sha256=sha(G/'pilot_replay_output.json'),pilot_input_sha256=task['input_sha256']))
write(R/'PINS.json',dict(utc=now(),files=rows,gate_dependencies_identical=True,build928_authenticated=True,job928_absence='The running job snapshot was created at step918, before step928 existed. Its step928 files are absent, not differing. The new Eye package is authenticated against its delivered BUILD_FREEZE; the operative shared gate/engine dependency bytes all match the running job.',pilot_exact=True))
charge('0_pins_compile_and_pilot',time.monotonic()-t);stage('0_CHECKPOINT',pilot_exact=True)
