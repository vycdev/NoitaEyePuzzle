"""Post-seal reproduction, inherited implementation pins and compact bulk receipt."""
from sc1255_model import *
from sc1255_baseline import replay


def main():
    clock('post_seal_audit')
    freeze=read(R/'FREEZE1255.json');unchanged=[]
    for record in freeze['code']+[freeze['binary']]:
        assert pin(ROOT/record['path'])==record
        unchanged.append(record['path'])
    historical=[]
    for record in read(R/'PINS1255.json')['pins']:
        assert pin(ROOT/record['local']['path'])==record['local']
        assert sha((ROOT/record['original']).read_bytes())==record['local']['sha256']
        historical.append(record['original'])
    for record in read(R/'REUSE1255.json')['frozen_baseline']:
        assert sha((ROOT/record['path']).read_bytes())==record['sha256']
        assert sha(subprocess.check_output(['git','show',record['commit']+':'+record['path']]))==record['sha256']
    checks=[];calls=[]
    for job in read(R/'INPUTS1255.json')['jobs']:
        assert pin(ROOT/job['input']['path'])==job['input']
        assert pin(ROOT/job['answer']['path'])==job['answer']
        p,a=plant(job['language'],job['seed'],2)
        fixed=[None if z in job['unknown'] else row for z,row in enumerate(a['key']['T'])]
        assert read(ROOT/job['input']['path'])==dict(packet=p,B=a['key']['B'],fixed=fixed)
        assert read(ROOT/job['answer']['path'])==a
        assert replay(p,a['key'])
        checks.append(dict(tag=job['tag'],k=job['k'],input_reproduced=True,answer_reproduced=True))
    for k in freeze['k_ladder']:
        sp=R/f'SEAL_k{k}.json'
        if not sp.exists():continue
        seal=read(sp);grade=read(R/f'GRADE_k{k}.json')
        for record,g in zip(seal['outputs'],grade['grades']):
            assert pin(ROOT/record['output']['path'])==record['output']
            result=read(ROOT/record['output']['path'])
            job=next(j for j in read(R/'INPUTS1255.json')['jobs'] if j['k']==k and j['language']==record['language'])
            packet=read(ROOT/job['input']['path'])
            if result.get('key'):
                assert replay(packet['packet'],result['key'])
                assert result['key']['B']==packet['B']
                assert all(row is None or row==result['key']['T'][z] for z,row in enumerate(packet['fixed']))
            assert g['certified']==bool(result.get('key'))
            calls.append(dict(tag=record['tag'],sealed_hash_verified=True,certified=g['certified']))
    dump('AUDIT1255',dict(utc=utc(),all_pass=True,frozen_files_unchanged=unchanged,
                         historical_pins_unchanged=historical,input_reproduction=checks,calls=calls,
                         scope='Input and answer reproduction, sealed output hashes and exact physical certificates only; no search or regrading.'))
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and '/cache/' not in str(p) and '/tmp/' not in str(p)]
    dump('BULK_MANIFEST1255',dict(utc=utc(),files=files,total_bytes=sum(x['bytes'] for x in files),
         dependencies='Python3.12, python-sat1.9.dev17/Glucose4, clang++ C++17. No package installation.',
         regeneration='python -B scripts/sc1255_restore.py --fetch-sources restores exact public prose and schema pins and checks all ladder input/answer hashes without reading retained answers or searching. Original run order: sc1255_stage0.py; sc1255_controls.py; sc1255_campaign.py freeze (push); sc1255_campaign.py prepare; sc1255_campaign.py. These historical timed commands enforce the original deadline and retain existing outputs. New repetitions require a new task directory/clock; never overwrite these receipts.',
         source_corrections='INITIAL reservations admitted PG75563 (manual); SECOND admitted PG75564 (popular science). Both superseded before all plants. Final fiction-subject preflight reserves PG75562/75565 and the same two Finnish works.'))
    clock('post_seal_audit_complete')


if __name__=='__main__':main()
