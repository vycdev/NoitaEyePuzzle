"""Copy and seal all five completed puzzle outputs without opening answers."""
from gr1372_prepare import *
clock('stage1_seal_before')
assert read(R/'STAGE0.json')['status']=='PASS'
assert (J/'state').read_text().strip() in ('finished','failed','expired')
result=read(JOB/'results/bank2_fresh_1362/generated/RESULT.json')
write(R/'LONGJOB_RESULT.json',result)
rows=[]
for row in result['cases']:
 tag=row['tag'];out=row.get('sealed_output')
 if out is None:rows.append(dict(tag=tag,status='not_run'));continue
 check(JOB/out['path'],out);check(JOB/row['seal']['path'],row['seal'])
 dest=R/'sealed'/(tag+'.json');dest.parent.mkdir(parents=True,exist_ok=True)
 shutil.copy2(JOB/out['path'],dest);assert pin(dest)['sha256']==out['sha256']
 original=read(JOB/row['seal']['path'])
 write(R/'worker_seals'/(tag+'.json'),original)
 rows.append(dict(tag=tag,origin=str(JOB/out['path']),output=dict(pin(dest),path=str(dest.relative_to(ROOT))),worker_seal=pin(JOB/row['seal']['path']),wall_seconds=row['wall_seconds'],status=row['status']))
write(R/'SEAL.json',dict(utc=utc(),rows=rows,job_result=pin(JOB/'results/bank2_fresh_1362/generated/RESULT.json'),answers_opened_hashed_copied=0,rule='All selected fresh endpoints committed and pushed before any answer content; >=1007/1027 and legal exact all-nine forward/inverse/prefix and same-ciphertext witnesses; null uncertified and A27v3 rejected.',gate_scope='29-card L1249 supplied readers,3/8 known; no Eye run authorization',clock=clock('stage1_seal_complete')))
print('SEALED',len(rows),'outputs; no answers opened')
