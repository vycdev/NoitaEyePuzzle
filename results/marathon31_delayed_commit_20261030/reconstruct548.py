"""Rebuild known frozen IDs in empty storage, using no ignored historical packets."""
from common548 import *
import sys,subprocess
import study548 as S
from second548 import verify
from audit548 import independent
def main():
    # A delivery-only deterministic reconstruction, no new research draw. Its
    # execution deadline is current time; original START remains immutable.
    folder=G/(sys.argv[1] if len(sys.argv)>1 else 'empty_reconstruction');folder.mkdir(exist_ok=False)
    design=json.loads((D/'DESIGN.json').read_text());jobs=[dict(id=a,trial=t,stage='pilot') for t in S.balanced(design['pilot_base'],8) for a in ['K0']+design['arms']]
    save(str(folder.relative_to(D))+'/jobs.json',jobs)
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker548.cjs'),str(folder/'jobs.json'),str(folder/'packets.jsonl'),str(time.time()+1200)],check=True,env=env(),timeout=1200)
    expected=json.loads((D/'PILOT_CHECKPOINT.json').read_text());original=next(x for x in expected['files'] if x['path'].endswith('/packets.jsonl'))
    assert pin(folder/'packets.jsonl')['sha256']==original['sha256']
    qs=S.rows(folder/'packets.jsonl');by={(q['id'],q['trial']):q for q in qs};rows=[];chars=0
    for q in qs:
        if q['control']:S.null_verify(q,by[q['parent_id'],q['trial']])
        else:chars+=verify(q)
        r=S.score(q)
        for name,value in independent(q['S']).items():assert r[name]==value
        rows.append(r)
    with (folder/'scores.jsonl').open('w') as f:
        for r in rows:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
    expected_scores=next(x for x in expected['files'] if x['path'].endswith('/scores.jsonl'));assert pin(folder/'scores.jsonl')['sha256']==expected_scores['sha256']
    summary=S.aggregate(rows,8);assert summary==json.loads((D/'PILOT_SUMMARY.json').read_text());S.export(str(folder.relative_to(D))+'/summary',summary)
    assert (folder/'summary.md').read_bytes()==(D/'PILOT_SUMMARY.md').read_bytes()
    from fixtures548 import fixture_rows
    cases=json.loads((D/'FINALIZER_FIXTURES.json').read_text())['fixtures']
    for q in cases:
        r=fixture_rows(q['arm'],q['case']);raw=(json.dumps(r,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();assert hashlib.sha256(raw).hexdigest()==q['rows']['sha256']
        z=S.aggregate(r,32);assert hashlib.sha256((json.dumps(z,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()).hexdigest()==q['summary']['sha256']
        assert hashlib.sha256((S.table(z)+'\n'+S.prose(z)).encode()).hexdigest()==q['rendered']['sha256']
    save('EMPTY_RECONSTRUCTION.json',dict(status='PASS',requires_old_generated_inputs=False,known_frozen_packets=len(qs),physical_characters=chars,score_rows=len(rows),finalizer_cases=len(cases),files=[pin(folder/x) for x in ('jobs.json','packets.jsonl','scores.jsonl','summary.json','summary.md')],scope='Same original frozen IDs and settings, public books and committed prototypes; no fresh scientific group or power regrade.'))
if __name__=='__main__':main()
