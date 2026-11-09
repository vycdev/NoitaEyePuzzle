"""Resume validated durable calls; retain original science and absolute cap."""
from m1r1210_common import *
def main():
 f=read(R/'RESUME_FREEZE_JOB1210.json');top=R/'FREEZE_JOB1210.json';assert f['decoder_freeze']==pin(top)
 for p in f['code_pins']:assert pin(ROOT/p['path'])==p
 assert int(os.environ.get('LONGJOB_WORKERS','1'))==1;assert disk('readonly_resume_start')
 relative=str(top.relative_to(ROOT));commit=subprocess.check_output(['git','--no-optional-locks','log','-1','--format=%H','--',relative],text=True).strip();assert hashlib.sha256(subprocess.check_output(['git','--no-optional-locks','show',commit+':'+relative])).hexdigest()==pin(top)['sha256']
 write(G/'basepre/DECODER_FREEZE_COMMIT1210.json',dict(commit=commit,freeze=pin(top)))
 seed=read(R/'RESUME_ADOPTION1210.json');p=G/'basepre/job_production';s=read(p/'PROGRESS.json')
 for tag,row in seed['completed'].items():
  assert s['completed'][tag]==row
  for field in ['input','output','resource']:
   item=row['seal'].get(field)
   if item:assert pin(ROOT/item['path'])==item
 # A restart may contain additional completed work, but never loses/repeats
 # the twelve adopted qualification/pilot/gate calls.
 os.execv(PY,[PY,'-B','scripts/m1r1210_resume_job.py','--freeze',str(top),'--state',str(p)])
if __name__=='__main__':main()
