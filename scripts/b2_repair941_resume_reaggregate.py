"""Exercise within-case checkpoint reuse on a preserved COPY of the graded pilot."""
from b2_repair941_common import *
t=time.monotonic();stage('4_WITHIN_CASE_RESUME_START')
src=G/'pilot';base=G/'resume_reaggregate';assert not base.exists();shutil.copytree(src,base)
# Model the crash point after a durable chunk but before the case output/seal.
# Preserve the copied completed artifacts rather than deleting any answer record.
archive=G/'development/reaggregate_original_outputs';archive.mkdir(parents=True,exist_ok=True)
case='00_PLANT'
for relative in [f'grades/{case}.json',f'outputs/{case}.json',f'outputs/{case}.seal.json','RESULT.json']:
 p=base/relative;q=archive/relative;q.parent.mkdir(parents=True,exist_ok=True);p.replace(q)
state=read(base/'PROGRESS.json');state['completed_cases'].remove(case);state['partial_label']='INCOMPLETE';write(base/'PROGRESS.json',state)
before={str(p.relative_to(base)):dict(sha256=sha(p),mtime_ns=p.stat().st_mtime_ns) for p in (base/'chunks').glob('*/*.json')}
env=os.environ.copy();env['LONGJOB_WORKERS']='1'
with (G/'reaggregate.log').open('w') as log:
 subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/b2_repair941_longjob.py','--mode','pilot','--output',str(base.relative_to(ROOT)),'--resume'],cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=60)
after={n:dict(sha256=sha(base/n),mtime_ns=(base/n).stat().st_mtime_ns) for n in before}
pr=read(base/'PROGRESS.json');assert before==after and pr['session_history'][-1]['resumed_chunks']==1 and pr['session_history'][-1]['new_chunks']==0
assert read(base/'RESULT.json')['label']=='PILOT_PASS'
x=read(R/'RESUME_TEST.json');x['within_case_reaggregate']=dict(label='PASS',fixture='copy of already graded pilot, simulated crash before case seal',retained_originals=str(archive.relative_to(R)),all_chunks_unchanged=len(before),resumed_chunks=1,new_chunks=0,before_after_digest=digest(before),result_sha256=sha(base/'RESULT.json'));write(R/'RESUME_TEST.json',x)
charge('4_within_case_checkpoint_reuse',2*(time.monotonic()-t));stage('4_WITHIN_CASE_RESUME_CHECKPOINT',resumed_chunks=1,new_chunks=0)
