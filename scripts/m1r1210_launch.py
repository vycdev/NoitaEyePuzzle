"""Long-job entry point: verify copied assets and publication, then resume."""
from m1r1210_common import *
def main():
 fpath=R/'FREEZE_JOB1210.json';f=read(fpath)['runtime'];assert int(os.environ.get('LONGJOB_WORKERS','1'))==1
 for row in f['pins']+[f['engine']]:assert pin(ROOT/row['path'])==row,('FROZEN_PIN_DRIFT',row['path'])
 assert disk('longjob_start')
 relative=str(fpath.relative_to(ROOT));commit=subprocess.check_output(['git','log','-1','--format=%H','--',relative],text=True).strip();assert hashlib.sha256(subprocess.check_output(['git','show',commit+':'+relative])).hexdigest()==pin(fpath)['sha256']
 assert subprocess.run(['git','merge-base','--is-ancestor',commit,'refs/remotes/origin/main']).returncode==0
 write(G/'basepre/DECODER_FREEZE_COMMIT1210.json',dict(commit=commit,freeze=pin(fpath)))
 os.execv(PY,[PY,'-B',str(ROOT/'scripts/m1r1210_job.py'),'--freeze',str(fpath),'--state',str(G/'basepre/job_production')])
if __name__=='__main__':main()
