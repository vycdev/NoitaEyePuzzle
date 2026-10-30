"""Rebuild missing ignored carriers/rows from public books and frozen prototypes.

Unlike historical stage controllers, this delivery reproducer has a fresh local
deadline and never changes the experiment clock, settings, or result receipts.
"""
import sys
sys.dont_write_bytecode=True
from common523 import *
import argparse,subprocess
import study523 as S
from fixtures523 import fixture_rows
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',default='generated/reconstruction');args=ap.parse_args()
    out=(D/args.output).resolve();assert out.is_relative_to(G.resolve());out.mkdir(exist_ok=False)
    for f in ('STAGE1_FREEZE.json','PILOT_FREEZE.json','MAIN_FREEZE.json'):checkseal(f)
    design=json.loads((D/'DESIGN.json').read_text());gate=json.loads((D/'PILOT_GATE.json').read_text());checks=[]
    for stage,n,arms in (('pilot',8,design['arms']),('main',32,gate['surviving_arms'])):
        target=out/stage;target.mkdir();base=design[stage+'_base'];jobs=[dict(id=a,trial=t,stage=stage) for t in S.balanced(base,n) for a in ['K0']+arms]
        src=target/'jobs.json';src.write_text(json.dumps(jobs,indent=2,sort_keys=True)+'\n');dst=target/'packets.jsonl'
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker523.cjs'),str(src),str(dst),str(time.time()+600)],check=True,cwd=ROOT,env=env(),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=600)
        old=json.loads((D/(stage.upper()+'_CHECKPOINT.json')).read_text());expected=next(x for x in old['files'] if x['path'].endswith('/packets.jsonl'));got=pin(dst);assert got['sha256']==expected['sha256'] and got['bytes']==expected['bytes']
        qs=S.rows(dst);by={(q['trial'],q['id']):q for q in qs};rs=[]
        for q in qs:
            if q['control']:S.null_verify(q,by[q['trial'],q['parent_id']])
            else:S.verify(q)
            rs.append(S.score(q))
        scores=target/'scores.jsonl';scores.write_text(''.join(json.dumps(r,sort_keys=True,allow_nan=False)+'\n' for r in rs));expected=next(x for x in old['files'] if x['path'].endswith('/scores.jsonl'));assert pin(scores)['sha256']==expected['sha256']
        z=S.aggregate(rs,n);assert z==json.loads((D/(stage.upper()+'_SUMMARY.json')).read_text());assert S.table(z)+'\n'+S.prose(z)==(D/(stage.upper()+'_SUMMARY.md')).read_text()
        checks.append(dict(stage=stage,packets=len(qs),packet_sha256=got['sha256'],scores_sha256=pin(scores)['sha256'],aggregate_and_rendered_summary='MATCH'))
    count=0;fix=out/'fixtures';fix.mkdir()
    for f in json.loads((D/'FINALIZER_FIXTURES.json').read_text())['fixtures']:
        rs=fixture_rows(f['arm'],f['case']);p=fix/(f['arm']+'_'+f['case']+'_rows.json');p.write_text(json.dumps(rs,indent=2,sort_keys=True,allow_nan=False)+'\n');assert pin(p)['sha256']==f['rows']['sha256']
        z=S.aggregate(json.loads(p.read_text()),32);assert z[f['arm']]['verdict']==f['want'];text=S.table(z)+'\n'+S.prose(z);assert __import__('hashlib').sha256(text.encode()).hexdigest()==f['rendered']['sha256'];count+=1
    receipt=dict(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),stages=checks,serialized_fixtures=count,scope='Fresh empty-output deterministic reconstruction. No new draws or empirical cohort; historical settings and reference receipts remain unchanged.')
    (out/'RECEIPT.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps(receipt,indent=2))
if __name__=='__main__':main()
