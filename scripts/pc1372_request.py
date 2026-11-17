"""Write only the owner-requested local PORTFOLIO long-job request."""
from gr1372_prepare import *
clock('stage2_request_before')
f=read(P/'FREEZE.json')
for r in f['runtime_sources']:check(ROOT/r['path'],r)
assert read(P/'SMOKE.json')['status']=='PASS'
rev=subprocess.check_output(['git','log','-1','--format=%H','--','scripts/pc1372_job.py'],text=True).strip()
remote=subprocess.check_output(['git','ls-remote','origin','refs/heads/main'],text=True).split()[0]
assert subprocess.run(['git','merge-base','--is-ancestor',rev,remote]).returncode==0,'WRAPPER_NOT_PUSHED'
current=read(J/'current.json')
assert current['name']!='portfolio_cont_1372','ALREADY_ACCEPTED'
for path in (J/'history').glob('*/current.json'):
 old=read(path);assert old['name']!='portfolio_cont_1372','ALREADY_RUN'
request=dict(name='portfolio_cont_1372',step=1372,command=['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/pc1372_job.py','--resume'],max_hours=12,workers=2,purpose='Continue the two sealed English synthetic PORTFOLIO puzzle plants under unchanged1298 search,frozen1360 input-only acceptance and remaining seeds,for later sealed gate grading.')
dest=ROOT/'results/longjob/generated/REQUEST.json'
assert not dest.exists(),'EXISTING_REQUEST_PRESERVED'
write(dest,request)
write(P/'REQUEST_STATUS.json',dict(requested_utc=utc(),request=request,wrapper_revision=rev,status='WRITTEN_NOT_ACCEPTED',accepted=False,current_name=current['name'],current_state=(J/'state').read_text().strip(),clock=clock('stage2_request_written')))
print('REQUEST WRITTEN portfolio_cont_1372',read(P/'REQUEST_STATUS.json')['requested_utc'])
