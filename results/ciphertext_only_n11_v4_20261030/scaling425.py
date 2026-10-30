"""Matched60s native receipts, observational first-base costs, censored fits.

Only named349 validation/development inputs are read; no417 files or packets.
The diagnostic executable links unchanged search349.cpp with observer425.cpp.
Historical masses/selection are never recomputed by the diagnostic companion.
"""
import datetime
import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
import common425 as c
c.install()
from solver270 import aligned_distance,parse_witness,legal,physical

def read(path):return json.loads(path.read_text())

def archive(path):
    local=c.FROZEN/path
    if local.exists():return local
    p=c.REPO.parent/'NoitaEyePuzzle-lane5/results/ciphertext_only_n9_v4_20261030'/path
    assert p.exists(),str(p)
    return p

def historical():
    rows=[];pins={}
    for n,tags in [(7,range(197450000,197450008)),(9,range(349200000,349200008))]:
        in_seal=read(c.FROZEN/('VALIDATION_INPUT_SEAL.json' if n==7 else 'DEVELOPMENT_INPUT_SEAL.json'))['files']
        out_seal=read(c.FROZEN/('VALIDATION_OUTPUT_SEAL.json' if n==7 else 'DEVELOPMENT_OUTPUT_SEAL.json'))['files']
        for i,tag in enumerate(tags):
            inp=f'generated/solver/packet{tag}.input.json';p=archive(inp)
            assert c.digest(p)==in_seal[inp]
            packet=read(p);params,ct,ans=c.history().make_case(n,4,tag)
            assert packet==json.loads(json.dumps(dict(tag=tag,params=params,ciphertext=ct)))
            truth=c.canon(x for b in ans['plaintext'] for x in b)
            topstem=f'val4{tag}' if n==7 else f'dev{tag}'
            topname=f'generated/solver/{topstem}.output.json';top=archive(topname)
            assert c.digest(top)==out_seal[topname]
            result=read(top);pins[str(top)]=c.digest(top);pins[str(p)]=c.digest(p)
            stems=[topstem] if n==7 else result['replicate_stems']
            for rep,stem in enumerate(stems):
                outpath=archive(f'generated/solver/{stem}.output.json');r=read(outpath)
                if n==9:assert c.digest(outpath)==result['replicate_seals'][stem]
                pins[str(outpath)]=c.digest(outpath)
                seed=349070000+i if n==7 else (349210000+i)*10+rep
                selected=c.canon(x for b in r['selected_text'] or [] for x in b)
                rows.append(dict(N=n,tag=tag,rep=rep,stem=stem,cohort='349_validation' if n==7 else '349_development',arm='B1',native_seconds=60,
                    native_seed=seed,classes=len(r['classes']),planted_class_discovered=any(tuple(v['plaintext'])==truth for v in r['classes']),
                    selected_distance=aligned_distance(truth,selected,params['a']) if selected else None,
                    stats=r['stats'],packet=packet,matched_fit_included=rep==0,source_output_sha256=c.digest(outpath)))
    c.save('SCALING_HISTORICAL_PINS.json',dict(files=pins,scope='349 eight N7 validation and eight N9 development packets only'))
    return rows

def fresh():
    rows=[]
    for name in ['PILOT','DEVELOPMENT','RUNG']:
        report=read(c.ROOT/(name+'.json'))
        for row in report.get('rows',[]):
            if row.get('is_null'):continue
            arm=row.get('arm',read(c.ROOT/'BUDGET_CHOICE.json')['chosen'])
            packet=read(c.ROOT/f"generated/solver/packet{row['tag']}.input.json")
            for rep,r in enumerate(row['native_runs']):
                op=c.ROOT/f"generated/solver/{r['stem']}.output.json"
                seed_result=read(op) if op.exists() else None
                distance=None
                if seed_result and seed_result['selected_text']:
                    answer=read(c.ROOT/f"generated/evaluator/packet{row['tag']}.answer.json")
                    distance=aligned_distance(c.canon(x for b in answer['plaintext'] for x in b),c.canon(x for b in seed_result['selected_text'] for x in b),packet['params']['a'])
                # Empty TSV from the interrupted fourth native run is not a
                # completed60/120s seed and is never counted as a failure draw.
                native_completed=r['stats'] is not None or r['postprocessing_completed'] or r['classes']>0
                rows.append(dict(N=11,tag=row['tag'],rep=rep,stem=r['stem'],cohort=name,arm=arm,native_seconds=60 if arm=='B1' else 120,
                    native_seed=r['native_seed'],classes=r['classes'],planted_class_discovered=r['planted_class_discovered'],selected_distance=distance,
                    stats=r['stats'],packet=packet,matched_fit_included=rep==0 and arm=='B1' and native_completed,native_completed=native_completed,
                    pipeline_completed=row['pipeline_completed'],pipeline_miss=row.get('miss_cause'),source_output_sha256=r['tsv_sha256']))
    return rows

def write_native(packet,path):
    p=packet['params'];path.write_text(' '.join(map(str,[p['n'],p['a'],p['f'],p['m']]))+'\n'+'\n'.join(' '.join(map(str,[len(b),*b])) for b in packet['ciphertext'])+'\n')

def compile_observer():
    target=c.ROOT/'generated/search349_observed'
    cmd=['clang++','-std=c++17','-O3',str(c.FROZEN/'search349.cpp'),str(c.ROOT/'observer425.cpp'),'-o',str(target)]
    child=subprocess.run(cmd,capture_output=True,text=True,check=True)
    c.save('OBSERVER_BUILD.json',dict(command=cmd,stderr=child.stderr,kernel_sha256=c.digest(c.FROZEN/'search349.cpp'),observer_sha256=c.digest(c.ROOT/'observer425.cpp'),binary_sha256=c.digest(target),
        semantics='Clock forwarding with counters observed between complete base draws; same RNG/search/actions/weights. Diagnostic exit only after first completed successful base. No posterior or gate output from this executable.'))
    return target

def observer_control(binary,packet):
    folder=c.ROOT/'generated/scaling';folder.mkdir(parents=True,exist_ok=True)
    path=folder/'control.native';write_native(packet,path)
    env=dict(os.environ,OBSERVER425_OUTPUT=str(folder/'control_event.json'))
    # An adjacent ciphertext double is impossible under every legal action,
    # independent of source support; use that for the no-completion probe.
    bad=json.loads(json.dumps(packet));bad['ciphertext'][0][1]=bad['ciphertext'][0][0]
    write_native(bad,folder/'negative.native')
    negatives=[]
    for name,exe,extra in [('original',c.ROOT/'generated/search349',{}),('observed',binary,env)]:
        r=subprocess.run([str(exe),str(folder/'negative.native'),str(folder/f'negative_{name}.tsv'),'0.03','425400000','0'],capture_output=True,text=True,check=True,env=dict(os.environ,**extra),timeout=30)
        stats=json.loads(r.stderr);negatives.append(stats)
    event=read(folder/'control_event.json')
    assert event['event']=='right_censored' and event['draws']==negatives[1]['draws'] and event['endpoint_tests']==negatives[1]['endpoint_tests'] and not negatives[1]['classes']
    # Full diagnostic run checks the event precedes final counters, and every
    # diagnostic output class independently re-encrypts; it is not used as a fit.
    env['OBSERVER425_OUTPUT']=str(folder/'positive_event.json')
    r=subprocess.run([str(binary),str(path),str(folder/'positive.tsv'),'1','3492100030','0'],capture_output=True,text=True,check=True,env=env,timeout=30)
    stats=json.loads(r.stderr);ev=read(folder/'positive_event.json')
    assert ev['event']=='first_complete_base' and ev['draws']<=stats['draws'] and ev['endpoint_tests']<=stats['endpoint_tests']
    checked=0
    for line in (folder/'positive.tsv').open():
        fields=line.rstrip().split('\t');key=parse_witness(fields[5:],packet['params']);text=c.history().old.decode(key,packet['ciphertext'])
        assert text is not None and legal(key) and physical(key,text)==packet['ciphertext']
        assert ''.join(map(str,c.canon(x for b in text for x in b)))==fields[4]
        checked+=1
    c.save('OBSERVER_CONTROL.json',dict(status='PASS',negative=negatives,negative_event=event,positive_stats=stats,positive_event=ev,physical_classes_checked=checked))

def probe(row,binary,start):
    folder=c.ROOT/'generated/scaling';stem=f"N{row['N']}_{row['tag']}_{row['arm']}_r{row['rep']}"
    path=folder/(stem+'.native');write_native(row['packet'],path);event=folder/(stem+'.first.json')
    env=dict(os.environ,OBSERVER425_OUTPUT=str(event),OBSERVER425_STOP_AT_FIRST='1')
    remaining=2400-(time.monotonic()-start)
    cap=min(180.,remaining-45)
    if cap<=0:return dict(event='NOT MEASURED',blocker='Stage4 forty-minute cap')
    run=subprocess.run([str(binary),str(path),str(folder/(stem+'.tsv')),str(cap),str(row['native_seed']),'0'],capture_output=True,text=True,check=True,env=env,timeout=cap+15)
    ev=read(event)
    if ev['event']=='first_complete_base':
        if row['stats']:
            assert ev['draws']<=row['stats']['draws'] and ev['endpoint_tests']<=row['stats']['endpoint_tests'],(row,ev)
        ev['receipt_sha256']=c.digest(event)
    else:
        ev.update(event='NOT MEASURED',blocker='Diagnostic wall cap reached before archived discovery work count; historical first event remains bounded by final counters')
    c.clock(stem+'_first_event_checkpoint')
    return ev

def fit(rows,unit,kind):
    import numpy as np
    from scipy.optimize import minimize
    from scipy.special import log_ndtr
    data=[]
    for r in rows:
        if not r['matched_fit_included']:continue
        event=r.get('first_event',{})
        if event.get('event')=='first_complete_base':cost=event[unit];observed=True
        elif r['classes']==0 and r['stats']:cost=r['stats'][unit];observed=False
        else:continue
        if cost>0:data.append((r['N'],math.log(cost),observed,r['tag']))
    if len(data)<4:return dict(status='INSUFFICIENT_DATA',n=len(data))
    ns=np.asarray([r[0] for r in data],float);y=np.asarray([r[1] for r in data]);observed=np.asarray([r[2] for r in data],bool)
    x=ns-9 if kind=='exponential' else np.log(ns/9)
    xx=np.column_stack([np.ones(len(x)),x]);ols=np.linalg.lstsq(xx[observed],y[observed],rcond=None)[0]
    sigma=max(.25,float(np.std(y[observed]-xx[observed]@ols)))
    def objective(v):
        sd=np.exp(v[2]);z=(y-xx@v[:2])/sd
        return float(np.sum(.5*z[observed]**2+v[2]+.5*math.log(2*math.pi))-np.sum(log_ndtr(-z[~observed])))
    runs=[minimize(objective,[ols[0],b,math.log(sigma)],method='L-BFGS-B',bounds=[(-100,100),(-100,100),(-5,12)]) for b in [float(ols[1]),0.,2.]]
    result=min(runs,key=lambda r:r.fun);v=result.x
    predictions={}
    for n in [7,9,11,13,17]:
        xn=n-9 if kind=='exponential' else math.log(n/9)
        predictions[str(n)]=math.exp(float(v[0]+v[1]*xn))
    residual=y[observed]-xx[observed]@v[:2]
    denominator=float(np.sum((y[observed]-np.mean(y[observed]))**2))
    return dict(status='FIT' if result.success else 'OPTIMIZER_WARNING',model=kind,unit=unit,n=len(data),observed=int(observed.sum()),right_censored=int((~observed).sum()),
        ln_cost_at_N9=float(v[0]),slope=float(v[1]),log_residual_SD=math.exp(float(v[2])),negative_log_likelihood=float(result.fun),AIC=6+2*float(result.fun),
        uncensored_log_R2=1-float(residual@residual)/denominator if denominator else None,median_cost=predictions,
        formula='exp(a+b*(N-9))' if kind=='exponential' else 'exp(a)*(N/9)^b',
        method='Descriptive lognormal accelerated-cost fit, including right-censored60s seeds via survival likelihood. First seed per case only; no population confidence or validated extrapolation.',
        optimizer_message=str(result.message),data=[dict(N=n,log_cost=y,observed=o,tag=t) for n,y,o,t in data])

def phase_profile(rows):
    from source_probability import probability
    from likelihood_signature import signature
    cases=[]
    for row in rows:
        if row['N']!=11 or row['arm']!='B1' or row['rep']!=0 or row['classes']==0:continue
        path=c.ROOT/f"generated/solver/{row['stem']}.tsv";n=row['classes']
        indices={round((n-1)*i/15) for i in range(16)};samples=[]
        for i,line in enumerate(path.open()):
            if i not in indices:continue
            fields=line.rstrip().split('\t');key=parse_witness(fields[5:],row['packet']['params'])
            before=time.monotonic();text=c.history().old.decode(key,row['packet']['ciphertext'])
            assert legal(key) and c.history().old.encode(key,text)==row['packet']['ciphertext'] and physical(key,text)==row['packet']['ciphertext'];verify=time.monotonic()-before
            before=time.monotonic();text=c.history().split(c.canon(x for b in text for x in b),row['packet']['params']['lengths']);sig=repr(signature(text));source=probability(row['packet']['params'],text);score=time.monotonic()-before
            samples.append(dict(index=i,physical_seconds=verify,source_seconds=score,positive_source=bool(source),signature_sha256=__import__('hashlib').sha256(sig.encode()).hexdigest()))
        cases.append(dict(tag=row['tag'],classes=n,samples=samples,linear_physical_forecast=n*sum(x['physical_seconds'] for x in samples)/len(samples),linear_source_forecast_without_memoization=n*sum(x['source_seconds'] for x in samples)/len(samples),
            caveat='Sixteen evenly spaced catalogue rows, descriptive only; source signature memoization may reduce this forecast. No full posterior or changed selection.'))
        if len(cases)==2:break
    return cases

def fit_control():
    checks=[]
    for kind,slope in [('exponential',.7),('power',5.)]:
        rows=[]
        for n in [7,9,11]:
            x=n-9 if kind=='exponential' else math.log(n/9)
            for j,residual in enumerate([-.3,-.1,.1,.3]):
                rows.append(dict(N=n,tag=425400100+n*10+j,matched_fit_included=True,classes=1,stats=None,
                    first_event=dict(event='first_complete_base',endpoint_tests=math.exp(10+slope*x+residual))))
        result=fit(rows,'endpoint_tests',kind)
        assert abs(result['ln_cost_at_N9']-10)<1e-4 and abs(result['slope']-slope)<1e-4,result
        for n in [13,17]:
            x=n-9 if kind=='exponential' else math.log(n/9)
            assert abs(math.log(result['median_cost'][str(n)])-(10+slope*x))<1e-3
        checks.append(dict(model=kind,intercept=result['ln_cost_at_N9'],slope=result['slope'],known_intercept=10,known_slope=slope))
    c.save('SCALING_FIT_CONTROL.json',dict(status='PASS',checks=checks,scope='Known independent log-linear synthetic cost data; excluded from research fits and recovery counts'))

def replay_missing_counters(rows,start):
    """Matched-cap diagnostics cannot recreate missing historical wall cutoffs."""
    for row in rows:
        if row['N']!=11 or row['cohort']!='PILOT' or not row['classes'] or row['stats'] is not None:continue
        cap=row['native_seconds']
        if 2400-(time.monotonic()-start)<cap+60:
            row['counter_replay']=dict(status='NOT RUN',blocker='Stage4 forty-minute cap')
            continue
        folder=c.ROOT/'generated/scaling';stem=f"counter_{row['tag']}_{row['arm']}_r{row['rep']}"
        inp=folder/(stem+'.native');out=folder/(stem+'.tsv');write_native(row['packet'],inp)
        native=subprocess.run([str(c.ROOT/'generated/search349'),str(inp),str(out),str(cap),str(row['native_seed']),'0'],capture_output=True,text=True,check=True,timeout=cap+30)
        stats=json.loads(native.stderr)
        row['counter_replay']=dict(status='COMPLETE',stats=stats,tsv_sha256=c.digest(out),tsv_bytes=out.stat().st_size,
            interpretation='New posthoc unchanged-kernel replay of the same seed/native cap. Machine load changes the final draw cutoff; these do not replace the lost original counters, gate outputs, discovery fractions or grading.')
        c.clock(stem+'_counter_checkpoint')

def publish_first_metrics(rows):
    lookup={r['stem']:r for r in rows if r['N']==11}
    for name in ['PILOT','DEVELOPMENT','RUNG']:
        path=c.ROOT/(name+'.json');report=read(path)
        for case in report.get('rows',[]):
            for seed in case.get('native_runs',[]):
                if seed['stem'] in lookup:
                    source=lookup[seed['stem']]
                    seed['first_event']=source['first_event']
                    if 'counter_replay' in source:seed['counter_replay']=source['counter_replay']
                elif seed['stats'] is not None:
                    seed['first_event']=dict(event='right_censored',draws=seed['stats']['draws'],endpoint_tests=seed['stats']['endpoint_tests'],seconds=seed['stats']['seconds'])
                else:seed['first_event']=dict(event='NOT MEASURED',blocker='Native run interrupted before counters/class catalogue were emitted')
        c.save(name+'.json',report)

def main():
    # All observer-build repairs/restarts remain charged to the first Stage4
    # checkpoint, not a fresh forty-minute allowance.
    prior=[json.loads(line) for line in (c.ROOT/'CLOCK.jsonl').read_text().splitlines() if json.loads(line)['stage']=='stage4_scaling_before']
    initial=prior[0] if prior else c.clock('stage4_scaling_before')
    start=read(c.ROOT/'START.json')['monotonic']+initial['awake_seconds']
    c.save('SCALING_START.json',dict(monotonic=start,checkpoint=initial,cap_seconds=2400))
    c.clock('stage4_scaling_run_or_resume')
    folder=c.ROOT/'generated/scaling';folder.mkdir(parents=True,exist_ok=True)
    rows=historical()+fresh()
    c.save('SCALING_PROTOCOL.json',dict(matched_native_seconds=60,fit='First native seed per plant only; eight349 N7/eight349 N9 plus425 primary pilot/development plants; no nulls orB2 in fits',
        censoring='No-complete-class seeds have costs strictly greater than their final counters. Completed first-base event recovered by forwarding the clock in an observational replay of unchanged source.',
        forecast='Both lognormal exponential and power models; endpoint tests and draws, no arbitrary wall-seconds conversion',checkpoint=c.clock('stage4_measurement_fixed')))
    binary=compile_observer()
    packet=next(r['packet'] for r in rows if r['tag']==349200003)
    observer_control(binary,packet)
    # Measure fitted first seeds first; remaining replicates supplement the table.
    order=sorted(range(len(rows)),key=lambda i:(not rows[i]['matched_fit_included'],rows[i]['N'],rows[i]['tag'],rows[i]['rep']))
    for i in order:
        row=rows[i]
        if row['classes']:
            row['first_event']=probe(row,binary,start)
        elif row['stats']:
            row['first_event']=dict(event='right_censored',draws=row['stats']['draws'],endpoint_tests=row['stats']['endpoint_tests'],seconds=row['stats']['seconds'])
        else:
            row['first_event']=dict(event='NOT MEASURED',blocker='Native run interrupted before complete counters were emitted')
        compact=[{k:v for k,v in r.items() if k!='packet'} for r in rows]
        c.save('SCALING_PROGRESS.json',dict(rows=compact,stage_seconds=time.monotonic()-start))
    replay_missing_counters(rows,start)
    fit_control()
    fits={unit:{kind:fit(rows,unit,kind) for kind in ['exponential','power']} for unit in ['draws','endpoint_tests']}
    fractions=[]
    for n in [7,9,11]:
        for arm in (['B1','B2'] if n==11 else ['B1']):
            group=[r for r in rows if r['N']==n and r['arm']==arm and (n!=11 or r['native_completed'])]
            first=[r for r in group if r['rep']==0]
            fractions.append(dict(N=n,arm=arm,seeds=len(group),planted_class_seeds=sum(r['planted_class_discovered'] for r in group),
                first_seeds=len(first),planted_class_first_seeds=sum(r['planted_class_discovered'] for r in first),
                caveat='All-seed fraction descriptive: sequential stopping makes later seeds selected; first-seed fraction is the matched comparison.'))
    profile=phase_profile(rows)
    publish_first_metrics(rows)
    elapsed=time.monotonic()-start
    c.save('SCALING.json',dict(status='COMPLETE',rows=[{k:v for k,v in r.items() if k!='packet'} for r in rows],fits=fits,fractions=fractions,phase_profile=profile,stage_seconds=elapsed,
        limitations=['Three sizes, different fresh cases and increasing alphabet/action geometry; empirical extrapolation is not a proven scaling law.','First complete physical class cost does not equal first planted/positive-source class cost or posterior recovery cost.','Frozen kernel has MAXN12 and supports m<=2; proportional N13/N17 cells require m3 and cannot run unchanged. Extrapolations are counterfactual summaries, not executable forecasts.','Historical source remains unchanged; diagnostic clock adds wall overhead but consumes the identical seeded work stream.','Whole-pipeline caps can interrupt verification/scoring even after native discovery; no readable unknown text or Eye inference.'],checkpoint=c.clock('stage4_scaling_checkpoint')))
    assert elapsed<=2400,'Stage4 forty-minute cap'
    print(json.dumps(dict(stage='scaling',seconds=elapsed,fits=fits,fractions=fractions)),flush=True)

if __name__=='__main__':main()
