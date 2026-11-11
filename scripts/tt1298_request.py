"""Submit only the fully checked, owner-directed synthetic TCTIME request."""
from tt1298_common import *
def submit():
    clock('stage3_request_before');v=read(R/'VERDICT.json');assert v['chosen_rung']=='en50' and not v['null']['stop_bug']
    assert read(R/'JOB_RESTART_TEST.json')['status']=='PASS';assert read(R/'AUDIT.json')['status']=='PASS'
    protocol=read(R/'JOB_PROTOCOL.json');jg=ROOT/'results/tctime_1298/generated';inputs=read(R/'LONGJOB_INPUTS.json')
    for p in protocol['pins']:assert pin(ROOT/p['path'])==p
    assert pin(jg/'JOB_PLAN.json')==inputs['plan'];assert len(inputs['rows'])==6
    req=dict(name='tctime_1298',step=1298,command=[PY,'-B','scripts/tt1298_longjob.py'],max_hours=48,workers=2,purpose='Measure whether the frozen unknown-name p29 50%-prefix decoder recovers four fresh source-disjoint practice plants while rejecting two nulls within14 worker-hours per case.')
    dump('REQUEST_READY',dict(request=req,chosen_rung='en50',plants=4,nulls=2,case_worker_seconds=50400,maximum_nominal_wall_hours=42,protocol=pin(R/'JOB_PROTOCOL.json'),inputs=pin(R/'LONGJOB_INPUTS.json'),restart_test=pin(R/'JOB_RESTART_TEST.json'),pilot_verdict=pin(R/'VERDICT.json'),synthetic_only=True,Eye_authorization=False))
    checkpoint('verified synthetic long job ready before queue submission')
    dest=ROOT/'results/longjob/generated/REQUEST.json';dest.parent.mkdir(parents=True,exist_ok=True)
    assert subprocess.run(['git','check-ignore','--quiet',str(dest.relative_to(ROOT))]).returncode==0
    blob=json.dumps(req,indent=2,sort_keys=True)+'\n'
    try:
        with dest.open('x') as f:f.write(blob)
        created=True
    except FileExistsError:
        existing=read(dest)
        if existing.get('name')!='tctime_1298':
            dump('REQUEST_STATUS',dict(created=False,blocked='Different unaccepted request already occupies the mandated queue file; preserved.',existing_name=existing.get('name'),ready=pin(R/'REQUEST_READY.json')));return False
        assert existing==req;created=False
    dump('REQUEST_STATUS',dict(created=created,requested=True,utc=utc(),name=req['name'],request_sha256=hashlib.sha256(blob.encode()).hexdigest(),path=str(dest.relative_to(ROOT)),max_hours=48,workers=2,plants=4,nulls=2,case_worker_seconds=50400))
    clock('stage3_request_after');return True
if __name__=='__main__':print(json.dumps(dict(requested=submit())))
