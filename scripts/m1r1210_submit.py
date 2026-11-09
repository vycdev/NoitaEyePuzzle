"""Submit the authorized request and inspect acceptance without intervention."""
from m1r1210_common import *
def status():
 p=ROOT/'results/longjob/generated/REQUEST.json';current=Path('/Users/vycdev/eyeloop/longjob/current.json');state=Path('/Users/vycdev/eyeloop/longjob/state')
 c=read(current)if current.exists()else None;s=state.read_text().strip()if state.exists()else None
 x=read(R/'REQUEST1210.json');x['checked_utc']=utc();x['current_read_only']=c;x['state_read_only']=s
 expected=x.get('request',{}).get('command')
 if c and c['name']=='basepre_job_1210'and(not expected or c['command']==expected):x.update(status='ACCEPTED',accepted_utc=dt.datetime.fromtimestamp(c['accepted'],dt.timezone.utc).isoformat(),deadline_utc=dt.datetime.fromtimestamp(c['deadline'],dt.timezone.utc).isoformat(),name=c['name'])
 elif p.with_suffix('.json.rejected').exists()and read(p.with_suffix('.json.rejected')).get('name')=='basepre_job_1210':x.update(status='REJECTED',reason='Runner moved this request to REQUEST.json.rejected')
 else:x.update(status='PENDING_RESUME'if expected and 'resume_launch'in ' '.join(expected)else'PENDING',reason='Runner has not yet accepted this exact command; external current state retained read-only')
 x.setdefault('checks',[]).append(dict(utc=utc(),status=x['status'],state=s,current_name=c.get('name')if c else None))
 dump('REQUEST1210',x);print(x['status'],x.get('deadline_utc',x.get('reason')),flush=True);return x
def main():
 clock('stage1_submission');assert disk('stage1_submission');test=read(R/'basepre/JOB_TEST1210.json');assert test['status']=='PASS'and test['Eye_imports']==0
 checkpoint('stage1 lifecycle test PASS before request')
 request=dict(name='basepre_job_1210',command=[PY,'-B','scripts/m1r1210_launch.py'],max_hours=46,workers=1,step=1210,purpose='Unchanged LONG_DECODER_FREEZE1206 BASEPRE designs: BEATTY17 then STERN17 then conditional COSTAS19, full sweep qualification, fresh R pilots and sealed98%+equivalence gates, one Eye R+4parents only after each PASS. One worker,6GiB children, one-hour deadline reserve and NOT_RUN_TIME.')
 p=ROOT/'results/longjob/generated/REQUEST.json';assert not p.exists(),'Existing request preserved; do not overwrite'
 write(p,request);dump('REQUEST1210',dict(status='PENDING',utc=utc(),request=request,request_pin=pin(p),freeze=pin(R/'FREEZE_JOB1210.json'),standin=pin(R/'basepre/JOB_TEST1210.json'),submitted=True));status();checkpoint('stage1 authorized BASEPRE request submitted')
if __name__=='__main__':status()if '--status'in sys.argv else main()
