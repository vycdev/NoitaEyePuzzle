"""Repair the publication scheduler, preserving every completed puzzle call."""
from m1r1210_common import *
from m1r1210_publish import publish
def main():
 clock('job_publication_repair');c=read(Path('/Users/vycdev/eyeloop/longjob/current.json'));assert c['name']=='basepre_job_1210';donor=Path(c['clone']);p=donor/'generated/m1r1210/basepre/job_production';s=read(p/'PROGRESS.json');assert not s['active']and s['Eye_imports']==0 and len(s['completed'])==12
 failure=read(p/'RESULT.json');assert failure['status']=='FAILED';assert 'index.lock' in Path('/Users/vycdev/eyeloop/longjob/job.log').read_text()
 dump('FAILED_JOB1210',dict(utc=utc(),current=c,state='failed',result=failure,completed_calls=12,Eye_imports=0,reason='Solver sandbox denies .git/index.lock; no protected-path workaround attempted',log=pin(Path('/Users/vycdev/eyeloop/longjob/job.log'))))
 dest=G/'basepre/job_production';assert not(dest/'PROGRESS.json').exists()
 for q in p.rglob('*'):assert not q.name.lower().startswith('eye_'),'No actual input copied by foreground'
 shutil.copytree(p,dest,dirs_exist_ok=True)
 for folder in ['answers','inputs']:
  for q in (donor/f'generated/m1r1210/basepre/{folder}').iterdir():
   if q.is_file()and any(t in q.name for t in ['qualification_M1_BEATTY17','pilot_M1_BEATTY17','gate_M1_BEATTY17']):
    out=G/f'basepre/{folder}'/q.name;out.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q,out)
 for tag,row in s['completed'].items():
  for field in ['input','output','resource']:
   item=row['seal'].get(field)
   if item:assert pin(ROOT/item['path'])==item
 dump('RESUME_ADOPTION1210',dict(utc=utc(),donor=str(donor),progress=pin(dest/'PROGRESS.json'),completed=s['completed'],calls_adopted=12,no_R_repeats=True,Eye_bytes_copied=0,original_deadline=c['deadline']))
 f=dict(utc=utc(),decoder_freeze=pin(R/'FREEZE_JOB1210.json'),publication_source=str(ROOT),original_runner_deadline_utc=dt.datetime.fromtimestamp(c['deadline'],dt.timezone.utc).isoformat(),workers=1,original_native_decoder_and_inputs_unchanged=True,publication='Worker never writes Git; requires source origin/main frozen GatePASS object matching exact gate result before actual input. Unpublished gates explicitly PUBLICATION_REQUIRED; no permission bypass.',deadline='min(original runner deadline,new runner deadline,old durable start+46h), minus1h guard',adoption=pin(R/'RESUME_ADOPTION1210.json'),code_pins=[pin(ROOT/f'scripts/{n}')for n in ['m1r1210_resume_job.py','m1r1210_resume_launch.py','m1r1210_verify.py','m1r1210_common.py']])
 dump('RESUME_FREEZE_JOB1210',f);publish(donor);checkpoint('readonly publication resume freeze and adopted12calls before new inputs')
 print('PREPARED12adopted;0Eyebytes;originaldecoderandcapsunchanged',flush=True)
if __name__=='__main__':main()
