"""Standalone reconstruction; new destination/clock, historical receipts preserved."""
from common602 import *
import re,sys
import reduce602 as R
from check_path602 import check_fresh_traces,replay
from tiny602 import cases,exact
from study602 import analyze,table
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def run(tag):
    assert re.fullmatch('[A-Za-z0-9_]+',tag)
    checkfreeze('FREEZE.json');dest=G/('reconstruct_'+tag);dest.mkdir(exist_ok=False);start=time.monotonic();deadline=time.time()+10800
    checks={};archive=rows(G/'archive/pairs.jsonl')[0];tr=rows(G/'archive/traces.jsonl')[0];z=replay(archive['original'],tr['trace']);assert z['S']==tr['result']['S']
    checks['archive_calls']=z['calls'];checks['tiny']=[exact(c) for c in cases()]
    assert checks['tiny']==load(D/'CONTROLS.json')['tiny']
    for stage,base,n,seed in (('pilot',602000000,8,602702),('main',602100000,32,602701)):
        if not (D/(stage.upper()+'_SUMMARY.json')).exists():continue
        sub=dest/stage;sub.mkdir();jobs=[dict(id=f,trial=t,stage=stage) for t in trials(base,n) for f in R.FAMILIES];save(sub/'jobs.json',jobs)
        for script,args in [('generate602.cjs',[sub/'jobs.json',sub/'originals.jsonl',deadline]),('null602.cjs',[sub/'originals.jsonl',sub/'nulls.jsonl',sub/'traces.jsonl',deadline])]:
            subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/script),*map(str,args)],cwd=ROOT,env=env(),check=True,timeout=max(1,deadline-time.time()))
        originals=rows(sub/'originals.jsonl');nulls=rows(sub/'nulls.jsonl');measured=R.make_rows(originals,nulls);save(sub/'rows.json',measured)
        consumer=check_fresh_traces(originals,nulls,rows(sub/'traces.jsonl'));save(sub/'trace_consumer.json',consumer)
        a=analyze(measured,seed);save(sub/'summary.json',a);(sub/'table.md').write_text(table(a))
        products={}
        for name in ('jobs.json','originals.jsonl','nulls.jsonl','traces.jsonl','rows.json'):
            old=load(G/stage/name) if name.endswith('.json') else rows(G/stage/name);new=load(sub/name) if name.endswith('.json') else rows(sub/name)
            assert canonical(old)==canonical(new),name;products[name]=True
        assert a==load(D/(stage.upper()+'_SUMMARY.json')) and table(a)==(D/(stage.upper()+'_TABLE.md')).read_text()
        if stage=='pilot':
            x,_,m,langs,_,_=R.contrast_matrix(measured);p=R.power(x,m,langs);old=load(D/'PILOT_POWER.json')
            assert all(p[k]==old[k] for k in p),'pilot power';save(sub/'power.json',p)
        checks[stage]=dict(products=products,summary=True,table=True,trace_consumer=consumer)
    checkfreeze('FREEZE.json');save(dest/'REBUILD.json',dict(status='PASS',new_start_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),seconds=time.monotonic()-start,checks=checks))
    print(str(dest/'REBUILD.json'))
if __name__=='__main__':run(sys.argv[1])
