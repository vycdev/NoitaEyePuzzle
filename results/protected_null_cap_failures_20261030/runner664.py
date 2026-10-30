#!/usr/bin/env python3
"""Four-role synthetic cap census; no retries and no replacement."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import argparse, datetime, hashlib, json, pathlib, random, subprocess, time
from collections import Counter, defaultdict
from scipy.stats import beta
from check664 import physical,null_check,measure,lags
from bounds664 import reduce_pairs
from recount664 import raw_again,verify as second_verify
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parent.parent;G=P/'generated'; G.mkdir(exist_ok=True)
START=datetime.datetime.fromisoformat('2026-10-30T10:51:45+00:00').timestamp(); DEADLINE=START+10800; RESERVE=1200
os.environ.update(EDIT_NAMESPACE='523000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')

def save(path,x): path.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def clock(stage):
    t=time.time(); r={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_awake':t-START,'remaining':DEADLINE-t}
    with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
    if t>=DEADLINE-RESERVE:raise TimeoutError('delivery reserve')
    return r

def cp(k,n):
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None

def validate_ledger(rows):
    if not rows:raise ValueError('empty ledger')
    seen={}
    for r in rows:
        key=(r['trial'],r['arm'])
        if key in seen:raise ValueError('duplicate identity')
        if r['arm'] not in ('DICE24','K0') or r.get('original_C5') not in (True,False) or type(r['original_C5']) is not bool:raise ValueError('invalid original/role')
        if r.get('status') not in ('OK','FAIL'):raise ValueError('invalid status')
        if r['status']=='OK' and type(r.get('null_C5')) is not bool:raise ValueError('invalid null')
        if r['status']=='FAIL' and r.get('null_C5') is not None:raise ValueError('failure as success')
        attempts=r['attempts']
        if r['status']=='OK' and (len(attempts)!=9 or any(type(x)!=int or not 1<=x<=100000 for x in attempts)):raise ValueError('bad success cap')
        if r['status']=='FAIL' and (not 1<=len(attempts)<=9 or attempts[-1]!=100000 or any(type(x)!=int or not 1<=x<=100000 for x in attempts)):raise ValueError('bad failure cap')
        if len(r['bodies'])!=len(attempts) or any(v['body']!=i or v['attempts']!=attempts[i] for i,v in enumerate(r['bodies'])):raise ValueError('bad bodies')
        seen[key]=r
    trials={t for t,a in seen}
    if set(seen)!={(t,a) for t in trials for a in ('DICE24','K0')}:raise ValueError('missing arm')
    for t in trials:
        a,b=seen[t,'DICE24'],seen[t,'K0']
        if (a['language'],a['book'])!=(b['language'],b['book']):raise ValueError('identity mismatch')
    return seen

def describe(values):
    if not values:return {'count':0,'min':None,'median':None,'p95':None,'max':None,'sum':0}
    a=sorted(values); n=len(a);return {'count':n,'min':a[0],'median':(a[(n-1)//2]+a[n//2])/2,'p95':a[int(.95*(n-1))],'max':a[-1],'sum':sum(a)}

def summary(rows,bootstrap_n=2000):
    seen=validate_ledger(rows); out={'groups':{},'contrasts':{},'failures':[], 'paired_failure':{}}
    for arm in ('DICE24','K0'):
        for label,pred in [('all',lambda x:True),('en',lambda x:x['language']=='en'),('fi',lambda x:x['language']=='fi')]+[(f'book:{b}',lambda x,b=b:x['book']==b) for b in sorted({r['book'] for r in rows})]:
            rr=[r for r in rows if r['arm']==arm and pred(r)];n=len(rr)
            if not n:continue
            failed=[r for r in rr if r['status']=='FAIL']; completed=[r for r in rr if r['status']=='OK']; body=[]
            for i in range(9):
                reached=[r for r in rr if len(r['attempts'])>i]; ff=[r for r in reached if r['status']=='FAIL' and len(r['attempts'])==i+1]
                body.append({'body':i,'reached':len(reached),'failed':len(ff),'attempts':describe([r['attempts'][i] for r in reached])})
            out['groups'][arm+'/'+label]={'attempted':n,'completed':len(completed),'failed':len(failed),'failure_rate':len(failed)/n,'exact_marginal_95_conditional':cp(len(failed),n),'bodywise':body,'accepted_proposals':describe([r['accepted'] for r in rr]),'free_positions':describe([v['free'] for r in rr for v in r['bodies']]),'protected_positions':describe([v['protected'] for r in rr for v in r['bodies']]),'null_seconds':sum(r['seconds'] for r in rr),'failure_seconds':sum(r['seconds'] for r in failed)}
            out['contrasts'][arm+'/'+label]=reduce_pairs([(int(r['original_C5']),None if r['status']=='FAIL' else int(r['null_C5'])) for r in rr])
            out['contrasts'][arm+'/'+label]['verdict']='INCOMPLETE_NULL' if failed else 'descriptive complete contrast; no primary cipher verdict'
        out['failures'] += [{'trial':r['trial'],'arm':arm,'language':r['language'],'book':r['book'],'original_C5':r['original_C5'],'attempts':r['attempts']} for r in rows if r['arm']==arm and r['status']=='FAIL']
    for label,pred in [('all',lambda x:True),('en',lambda x:x['language']=='en'),('fi',lambda x:x['language']=='fi')]+[(f'book:{b}',lambda x,b=b:x['book']==b) for b in sorted({r['book'] for r in rows})]:
        blocks=[(seen[t,'DICE24'],seen[t,'K0']) for t in sorted({r['trial'] for r in rows}) if pred(seen[t,'DICE24'])]
        if not blocks:continue
        d=[int(a['status']=='FAIL')-int(b['status']=='FAIL') for a,b in blocks];rng=random.Random(664190001)
        groups=defaultdict(list)
        for (a,b),v in zip(blocks,d):groups[a['language'],a['book']].append(v)
        draws=[]
        for _ in range(bootstrap_n):draws.append(sum(sum(rng.choice(g) for _ in g) for g in groups.values())/len(d))
        draws.sort();out['paired_failure'][label]={'n':len(d),'difference':sum(d)/len(d),'transitions':dict(Counter(f"{int(a['status']=='FAIL')}{int(b['status']=='FAIL')}" for a,b in blocks)),'pointwise_stratified_bootstrap_95':[draws[int(.025*bootstrap_n)],draws[int(.975*bootstrap_n)-1]],'replicates':bootstrap_n}
    return out

def generate(jobs,dest):
    jobpath=dest.with_suffix('.jobs.json');save(jobpath,jobs)
    with dest.with_suffix('.log').open('w') as log:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker664.cjs'),str(jobpath),str(dest),str(DEADLINE-RESERVE)],cwd=ROOT,stdout=log,stderr=log,check=True)
    return [json.loads(x) for x in dest.open()]

def audit(packets,jobs):
    d={(p['trial'],p['id']):p for p in packets};ids=('DICE24','DICE24_NULL','K0','K0_NULL')
    assert len(d)==len(packets) and set(d)=={(j['trial'],a) for j in jobs for a in ids}
    ledger=[];measures=[];chars=0
    for j in jobs:
        t=j['trial']; a=d[t,'DICE24']; b=d[t,'K0']
        assert a['pt']==b['pt'] and a['source_hash']==b['source_hash'] and a['book']==b['book'] and a['book']['id']==j['rotated_book'] and a['language']==b['language']==j['language']
        for arm in ('DICE24','K0'):
            o=d[t,arm];n=d[t,arm+'_NULL'];assert n['parent_id']==arm and n['source_hash']==o['source_hash'] and n['book']==o['book'] and n['language']==o['language']
            chars+=physical(o); mo=measure(o); assert raw_again(o['S'])==(mo['raw_hits'],mo['raw_opportunities']); measures.append({'trial':t,'arm':arm,**mo}); null_check(o,n)
            if n.get('FAIL'): mn=None
            else:
                mn=measure(n);assert raw_again(n['S'])==(mn['raw_hits'],mn['raw_opportunities']);measures.append({'trial':t,'arm':arm+'_NULL',**mn})
            receipt=n['null_receipt']; instr=n['instrument']; ledger.append({'trial':t,'arm':arm,'language':o['language'],'book':o['book']['id'],'status':'FAIL' if n.get('FAIL') else 'OK','original_C5':mo['C5'],'null_C5':mn['C5'] if mn else None,'attempts':receipt['attempts'],'accepted':receipt['accepted'],'seconds':instr['seconds'],'bodies':instr['bodyStats'],'trajectory':instr['trajectory'],'calls':instr['calls']})
    validate_ledger(ledger);return ledger,measures,chars

def write(rows,dest,name):
    result=summary(rows);assert second_verify(rows,result);save(dest/(name+'.json'),result)
    lines=['| arm | attempted | completed | failed | C5 bounds |','|---|---:|---:|---:|---|']
    for arm in ('DICE24','K0'):
        g=result['groups'][arm+'/all'];c=result['contrasts'][arm+'/all'];lines.append(f"| {arm} | {g['attempted']} | {g['completed']} | {g['failed']} | {c['bounds']} |")
    (dest/(name+'.md')).write_text('\n'.join(lines)+'\n');return result

def replay_equivalent(a,b):
    def scrub(p):
        p=json.loads(json.dumps(p));ins=p.get('instrument')
        if ins:
            ins.pop('seconds',None)
            for x in ins['bodyStats']:x.pop('seconds',None)
        return p
    return scrub(a)==scrub(b)

def discover(packets,name):
    live=[p for p in packets if not p.get('FAIL')];inp=G/(name+'.input.json');out=G/(name+'.out.json');save(inp,[{'S':p['S']} for p in live])
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(ROOT/'results/dice24_corner_forward_replication_v2_20261030/discover646.cjs'),str(inp),str(out)],check=True)
    found=json.loads(out.read_text()); assert len(found)==len(live) and all(a['H']==b['H'] for a,b in zip(live,found));return len(live)

def fixture(rows,dest,control=True,budget=True):
    dest.mkdir(parents=True,exist_ok=True)
    if not control:save(dest/'STOP.json',{'status':'FAILED_CONTROL'});return 'FAILED_CONTROL'
    if not budget:save(dest/'STOP.json',{'status':'BUDGET_STOP'});return 'BUDGET_STOP'
    try:write(rows,dest,'REPORT')
    except (ValueError,KeyError,AssertionError) as e:save(dest/'STOP.json',{'status':'FAILED_CONTROL','error':str(e)});return 'FAILED_CONTROL'
    return 'PASS'

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--stage',choices=['pilot','main'],required=True);args=ap.parse_args();clock('before_'+args.stage)
    pre=json.loads((P/'PREFLIGHT.json').read_text());assert pre['status']=='PASS'
    seal=json.loads((P/'PREPILOT_SEAL.json').read_text());
    for name,digest in seal['sha256'].items():assert hashlib.sha256((P/name).read_bytes()).hexdigest()==digest,name
    if args.stage=='main':assert json.loads((P/'PILOT_GATE.json').read_text())['status']=='PASS'
    start=time.monotonic();jobs=json.loads((P/(args.stage.upper()+'_JOBS.json')).read_text());packets=generate(jobs,G/(args.stage+'.jsonl'));ledger,measurements,chars=audit(packets,jobs);save(G/(args.stage+'_ledger.json'),ledger);save(G/(args.stage+'_measurements.json'),measurements);report=write(ledger,P,args.stage.upper()+'_REPORT');clock(args.stage+'_generated_audited')
    n=2 if args.stage=='pilot' else 8
    chosen=[]
    for lang in ('en','fi'):
        group=[j for j in jobs if j['language']==lang]; selected=[];books=set()
        for j in group:
            if j['rotated_book'] not in books:selected.append(j);books.add(j['rotated_book'])
            if len(selected)==n//2:break
        for j in group:
            if len(selected)>=n//2:break
            if j not in selected:selected.append(j)
        chosen+=selected
    if args.stage=='main':
        failed={r['trial'] for r in ledger if r['status']=='FAIL'};chosen += [j for j in jobs if j['trial'] in failed and j not in chosen]
    rerun=generate(chosen,G/(args.stage+'_replay.jsonl'));original={(p['trial'],p['id']):p for p in packets};assert all(replay_equivalent(p,original[p['trial'],p['id']]) for p in rerun); reledger,remeasures,rechars=audit(rerun,chosen)
    prior={(r['trial'],r['arm']):r for r in measurements};assert all(r==prior[r['trial'],r['arm']] for r in remeasures)
    slow=discover(rerun,args.stage+'_discovery');elapsed=time.monotonic()-start
    save(P/(args.stage.upper()+'_VALIDATION.json'),{'status':'PASS','physical_characters':chars,'replay_characters':rechars,'replayed_trials':[j['trial'] for j in chosen],'slow_discovery_packets':slow,'elapsed_seconds':elapsed,'failed_draws_replayed':sum(r['status']=='FAIL' for r in reledger)})
    if args.stage=='pilot':
        # Full-cap allowance is measured by historical instrument failure wall time with generous factor.
        cap=max(x['seconds'] for x in json.loads((P/'CAP_STRESS.json').read_text()))*4
        forecast=2*(elapsed*16+4*cap)+RESERVE; status='PASS' if forecast<=5400 and forecast<=DEADLINE-time.time() else 'UNPOWERED_RUNTIME'
        save(P/'PILOT_GATE.json',{'status':status,'pilot_seconds':elapsed,'allowance_each_full_cap_seconds':cap,'forecast_twice_main_plus_reserve':forecast,'null_failures':sum(r['status']=='FAIL' for r in ledger),'remaining_seconds':DEADLINE-time.time()})
    clock(args.stage+'_complete')
if __name__=='__main__':main()
