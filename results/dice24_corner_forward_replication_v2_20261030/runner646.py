"""Actual gated entry point, including bounded fixture mode."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[key]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import argparse,datetime,hashlib,json,pathlib,subprocess,time
from report646 import measure,write
from physical646 import verify_original,verify_null
from validation646 import check_identity,raw_lag_again,discover,bootstrap
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parent.parent; G=P/'generated'; DEADLINE=datetime.datetime.fromisoformat('2026-10-30T13:14:35+00:00').timestamp()
os.environ.update(EDIT_NAMESPACE='523000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G),NOITA_DATA_ROOT=str(ROOT))

def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
    now=time.time(); record={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_awake_seconds':now-(DEADLINE-10800),'remaining_seconds':DEADLINE-now}
    with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(record)+'\n')
    if now>=DEADLINE:raise TimeoutError(stage)

def generate(jobs,dest):
    jobfile=dest.with_suffix('.jobs.json');save(jobfile,jobs)
    with dest.with_suffix('.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(jobfile),str(dest),str(DEADLINE-1200)],cwd=ROOT,stdout=log,stderr=log,check=True)
    return [json.loads(line) for line in dest.open()]

def audit(packets,jobs):
    d={(q['trial'],q['id']):q for q in packets}; trials={q['trial'] for q in jobs}; assert len(d)==len(packets) and set(d)=={(t,a) for t in trials for a in ('DICE24','DICE24_NULL','K0')}; rows=[]; chars=0
    for t in sorted(trials):
        o=d[t,'DICE24']; k=d[t,'K0']; n=d[t,'DICE24_NULL'];job=next(j for j in jobs if j['trial']==t)
        assert o['source_hash']==k['source_hash'] and o['pt']==k['pt'] and o['book']==k['book'] and o['book']['id']==job['rotated_book'] and o['source_trial']==k['source_trial']==job['source_trial'] and o['key_trial']==k['key_trial']==job['key_trial']
        for q in (o,k):
            check_identity(q);chars+=verify_original(q);r=measure(q); assert raw_lag_again(q['S'])==(r['raw_hits'],r['raw_opportunities']);rows.append(r)
        if not n.get('FAIL'):
            verify_null(o,n); r=measure(n);assert raw_lag_again(n['S'])==(r['raw_hits'],r['raw_opportunities'])
        else:r=measure(n)
        rows.append(r)
    return rows,chars

def main(argv=None):
    parser=argparse.ArgumentParser();parser.add_argument('--fixture');parser.add_argument('--fixture-dir');parser.add_argument('--calibration-fail',action='store_true');parser.add_argument('--budget-exhausted',action='store_true'); args=parser.parse_args(argv)
    fixture=bool(args.fixture);out=pathlib.Path(args.fixture_dir) if fixture else P
    out.mkdir(parents=True,exist_ok=True)
    if args.calibration_fail or (not fixture and (not (P/'PREFLIGHT.json').exists() or json.loads((P/'PREFLIGHT.json').read_text()).get('status')!='PASS')):
        save(out/'STOP.json',{'status':'FAILED_CONTROL'});return 'FAILED_CONTROL'
    if not fixture:
        seal=json.loads((P/'PREPILOT_SEAL.json').read_text())
        for name,expected in seal['sha256'].items():
            if hashlib.sha256((P/name).read_bytes()).hexdigest()!=expected:raise RuntimeError('seal mismatch '+name)
    if args.budget_exhausted or time.time()>=DEADLINE-1200:
        save(out/'STOP.json',{'status':'BUDGET_STOP'});return 'BUDGET_STOP'
    if fixture:
        rows=json.loads(pathlib.Path(args.fixture).read_text());write(rows,out,'REPORT');return 'FIXTURE_PASS'
    if not (P/'POWER.json').exists() or json.loads((P/'POWER.json').read_text()).get('status')!='PASS':
        save(P/'STOP.json',{'status':'UNPOWERED'});return 'UNPOWERED'
    clock('before_pilot'); started=time.monotonic();jobs=json.loads((P/'PILOT_JOBS.json').read_text());packets=generate(jobs,G/'pilot.jsonl');rows,chars=audit(packets,jobs);save(P/'PILOT_ROWS.json',rows);table=write(rows,P,'PILOT_REPORT');
    picks=[]
    for lang in ('en','fi'):picks+=sorted({q['trial'] for q in packets if q['language']==lang})[:2]
    nslow=discover([q for q in packets if q['trial'] in picks],'pilot_discovery')
    regenerated=generate(jobs,G/'pilot_replay.jsonl');expected={(q['trial'],q['id']):q for q in packets};assert all(q==expected[q['trial'],q['id']] for q in regenerated);replayed,replaychars=audit(regenerated,jobs);assert {(r['trial'],r['id']):r for r in rows}=={(r['trial'],r['id']):r for r in replayed};assert write(replayed,G,'pilot_rebuilt')==table; boot=bootstrap(rows)
    elapsed=time.monotonic()-started; failures=sum(bool(q.get('FAIL')) for q in packets);forecast=elapsed*32+1200;status='INCOMPLETE_NULL' if failures else 'PASS' if forecast<=5400 and forecast<=DEADLINE-time.time() else 'UNPOWERED_RUNTIME';save(P/'PILOT_GATE.json',{'status':status,'seconds':elapsed,'forecast_twice_main_plus_reserve':forecast,'null_failures':failures,'characters':chars,'replayed_characters':replaychars,'replayed_blocks':len(jobs)//2,'slow_packets':nslow,'bootstrap':boot});clock('pilot_checkpoint')
    if status!='PASS':return status
    clock('before_main');jobs=json.loads((P/'MAIN_JOBS.json').read_text());packets=generate(jobs,G/'main.jsonl');rows,chars=audit(packets,jobs);save(P/'ROWS.json',rows);table=write(rows,P,'MAIN_REPORT');clock('main_checkpoint')
    clock('before_validation');pick=[]
    for lang in ('en','fi'):
        choices=[j for j in jobs if j['id']=='DICE24' and ('en' if j['trial']%9<3 else 'fi')==lang]; selected=[];seen=set()
        for j in choices:
            if j['rotated_book'] not in seen:selected.append(j['trial']);seen.add(j['rotated_book'])
            if len(selected)==4:break
        for j in choices:
            if len(selected)>=4:break
            if j['trial'] not in selected:selected.append(j['trial'])
        pick+=selected
    selectedjobs=[j for j in jobs if j['trial'] in pick]; regenerated=generate(selectedjobs,G/'main_replay.jsonl');expected={(q['trial'],q['id']):q for q in packets if q['trial'] in pick};assert len(regenerated)==len(expected) and all(q==expected[q['trial'],q['id']] for q in regenerated); rr,c=audit(regenerated,selectedjobs);prior={(r['trial'],r['id']):r for r in rows};assert all(r==prior[r['trial'],r['id']] for r in rr); nslow=discover(regenerated,'main_discovery');assert write(json.loads((P/'ROWS.json').read_text()),G,'main_rebuilt')==table;boot=bootstrap(rows)
    save(P/'VALIDATION.json',{'status':'PASS','physical_originals':len(jobs),'physical_characters':chars,'nulls_checked':sum(q['id']=='DICE24_NULL' and not q.get('FAIL') for q in packets),'raw_lag_recounts':sum(not q.get('FAIL') for q in packets),'regenerated_blocks':len(pick),'replay_characters':c,'replayed_trials':pick,'independent_rediscovery_packets':nslow,'rebuild_equal':True,'bootstrap':boot});clock('validation_checkpoint');return table['verdict']

if __name__=='__main__':main()
