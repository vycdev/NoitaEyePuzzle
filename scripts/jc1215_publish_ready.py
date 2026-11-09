"""Publish a sealed PASS while the worker is busy with an earlier Eye call.

The original verifier/publisher is used unchanged.  A task-local staging
mirror contains only synthetic gate inputs, outputs, resources and metadata.
No job-clone write, Eye payload copy or process intervention is performed.
"""
from jc1215_common import *
def main():
    clock('publication_ready_adapter');assert disk('publication_ready_adapter')
    current=read('/Users/vycdev/eyeloop/longjob/current.json');assert current['name']=='basepre_job_1210';donor=Path(current['clone']);p=donor/'generated/m1r1210/basepre/job_production';s=read(p/'PROGRESS.json')
    verify_only='--verify-only' in sys.argv
    passed=[n for n,d in s['designs'].items() if d.get('gate',{}).get('status')=='PASS']
    if verify_only:assert all((ROOT/f'results/m1red_1210_20261108/basepre/FREEZE_JOB_EYE1210_{n}.json').exists() for n in passed)
    ready=passed if verify_only else [n for n in passed if not (ROOT/f'results/m1red_1210_20261108/basepre/FREEZE_JOB_EYE1210_{n}.json').exists()]
    assert ready,'No unpublished PASS to stage'
    mirror=G/('publication_mirror_'+str(len(s['completed'])));mp=mirror/'generated/m1r1210/basepre/job_production';copied=[];proposals=[]
    for name,d in s['designs'].items():
        if d.get('gate',{}).get('status')!='PASS':continue
        gate=p/f'gate_{name}_RESULT.json';seal=p/f'gate_{name}_OUTPUT_SEAL.json';g=read(gate);outseal=read(seal)
        assert g['status']=='PASS' and g['owner_gate_credit'] and g['plant_successes']>=3 and outseal['all_sealed_before_answers']
        for q in [gate,seal]:
            rel=q.relative_to(donor);dest=mirror/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(q,dest);copied.append(dict(original=pin(q),copy=pin(dest)))
        for tag,row in outseal['calls'].items():
            assert tag.startswith('gate_'+name+'_')
            for field in ['input','output','resource']:
                item=row['seal'].get(field)
                if not item:continue
                rel=Path(item['path']);assert rel.is_relative_to('generated/m1r1210/basepre') and rel.name.startswith('gate_'+name+'_')
                source=donor/rel;dest=mirror/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(source,dest)
                assert (dest.stat().st_size,hashlib.sha256(dest.read_bytes()).hexdigest())==(item['bytes'],item['sha256'])
                copied.append(dict(path=str(rel),sha256=item['sha256'],bytes=item['bytes'],synthetic_gate_only=True))
        request=p/f'PUBLICATION_REQUEST_{name}.json';old=donor/f'results/m1red_1210_20261108/basepre/FREEZE_JOB_EYE1210_{name}.json'
        if request.exists() and not verify_only:proposal=read(request)['proposed_freeze'];origin='Exact worker proposal'
        elif old.exists() and not verify_only:proposal=read(old);origin='Exact prior published worker freeze'
        else:
            q=pin(gate);q['path']=str(gate.relative_to(donor))
            proposal=dict(design=name,gate=q,decoder=pin(ROOT/'results/m1red_1210_20261108/FREEZE_JOB1210.json'),one_Eye_R_call=True,Eye_cap=3600,parent_cap=3600,parents=4,Eye_bytes_not_yet_opened=True,utc=utc())
            origin='Canonical unchanged worker freeze schema built by authorized source from sealed PASS; timestamp is source publication time'
        write(mp/f'PUBLICATION_REQUEST_{name}.json',dict(proposed_freeze=proposal))
        proposals.append(dict(design=name,origin=origin,freeze=proposal))
    write(mp/'PROGRESS.json',s)
    # Importing this function does not run a solver or touch Eye input paths.
    # It rechecks every synthetic gate input/output/resource seal, owner rule,
    # decoder commitment, resource reaping, then performs source Git publish.
    from m1r1210_publish import publish
    with receipt_lock():
        if not verify_only:checkpoint('publication adapter serialized preflight')
        published=publish(mirror)
    if verify_only:assert published==[]
    dump('PUBLICATION_MIRROR_TEST1215' if verify_only else 'PUBLICATION_MIRROR1215',dict(utc=utc(),status='PASS',verification_only=verify_only,ready=ready,published=published,original_donor=str(donor),mirror=str(mirror),proposals=proposals,copied=copied,Eye_bytes_opened_or_copied=0,worker_clone_writes=0,scientific_change=False,verifier=pin(ROOT/'scripts/m1r1210_publish.py')))
    print(json.dumps(published),flush=True)
if __name__=='__main__':main()
