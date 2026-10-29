"""Independent audit and synthetic-only confirmation. Never opens Eye arrays."""
import os
for _key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_key]='1'
import sys
sys.dont_write_bytecode=True
import datetime as dt, hashlib, json, math, pathlib, subprocess, time
from collections import Counter
import numpy as np
from scipy.stats import rankdata, mannwhitneyu

ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'results/mixing_dial_confirmation_20261029'
GEN=OUT/'generated'
OLD=ROOT/'results/mixing_dial_flatness_20261029'
START=dt.datetime.fromisoformat('2026-10-29T05:59:39+00:00')
OPEN=[24,24,24,5,9,5,20,20,20]
NODE=['node','--single-threaded','--no-concurrent-recompilation','--no-concurrent-marking','--no-concurrent-sweeping','--v8-pool-size=1']
def now():return dt.datetime.now(dt.timezone.utc)
def put(name,x): (OUT/name).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def pin(path):
    p=ROOT/path
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def clock(stage):
    b=read('CLOCK_BASE.json');elapsed=max((now()-START).total_seconds(),b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9)
    row=dict(stage=stage,utc=now().isoformat(),awake_seconds=elapsed,remaining_seconds=10800-elapsed)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
    print(json.dumps(row),flush=True)
    if elapsed>=10800:raise RuntimeError('total cap')
    return elapsed
def begin(stage,cap):
    elapsed=clock(stage+' before');return time.monotonic()+min(cap,10800-elapsed-600)
def remaining(deadline):
    left=deadline-time.monotonic()
    if left<=0:raise RuntimeError('stage cap')
    return left
def env():return dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1')
def generate(name,jobs,deadline,mode):
    (GEN/(name+'_jobs.json')).write_text(json.dumps(jobs))
    with (GEN/'logs'/(name+'.log')).open('w') as log:
        subprocess.run(NODE+[str(ROOT/'scripts/mixing_dial_confirmation_20261029.cjs'),mode,str(GEN/(name+'_jobs.json')),str(GEN/(name+'_packets.jsonl')),str(time.time()+remaining(deadline))],cwd=ROOT,env=env(),stdout=log,stderr=subprocess.STDOUT,timeout=remaining(deadline),check=True)
    return [json.loads(x) for x in (GEN/(name+'_packets.jsonl')).read_text().splitlines()]
def qvalue(a,p):return sorted(a)[math.ceil(len(a)*p)-1]
def summary(a):return dict(n=len(a),median=qvalue(a,.5),central90=[qvalue(a,.05),qvalue(a,.95)])
def rank(a,x):
    le=sum(v<=x for v in a);ge=sum(v>=x for v in a)
    return dict(eye=x,le=le,ge=ge,raw_p=min(1.,2*(1+min(le,ge))/(len(a)+1)),**summary(a))
def pearson(a):
    n=int(sum(a));return (len(a)*int(np.dot(a,a))-n*n)/n if n else None
def rho(a,b):
    a=rankdata(a);b=rankdata(b);a-=a.mean();b-=b.mean();den=np.linalg.norm(a)*np.linalg.norm(b)
    return float(a@b/den) if den else None
def features(p,second=True):
    S=[np.asarray(s,dtype=np.int64) for s in p['S']]
    rm=[np.asarray(m,dtype=bool) for m in p['repeat_mask']]
    masks={k:[np.arange(len(s))<o if k=='b' else r if k=='c' else (np.arange(len(s))<o)|r if k=='bc' else np.zeros(len(s),bool) for s,o,r in zip(S,OPEN,rm)] for k in ['flatness','b','c','bc']}
    out={}
    for k,mask in masks.items():
        counts=[np.bincount(s[~m],minlength=83) for s,m in zip(S,mask)]
        out[k]=pearson(sum(counts))
        if k in ['flatness','b','bc']:out['rho_'+k]=rho(sum(counts[::2]),sum(counts[1::2]))
    if second:
        # Both ends must survive the opening mask; never bridge bodies or gaps.
        counts=np.zeros(83*83,dtype=np.int64);gaps=[]
        for s,o in zip(S,OPEN):
            s=s[o:];counts+=np.bincount(s[:-1]*83+s[1:],minlength=83*83)
            last={}
            for t,v in enumerate(s):
                if int(v) in last:gaps.append(t-last[int(v)])
                last[int(v)]=t
        assert np.trace(counts.reshape(83,83))==0
        out.update(transition=pearson(counts.reshape(83,83)[~np.eye(83,dtype=bool)]),gap_mean=float(np.mean(gaps)),gap_q90=qvalue(gaps,.9),EW=out['rho_b'])
    return out
def balanced(base,n):
    en=[];fi=[]
    for t in range(base,base+10000):
        a=en if t%9<3 else fi
        if len(a)<n//2:a.append(t)
        if len(en)==len(fi)==n//2:return [v for pair in zip(en,fi) for v in pair]
    raise AssertionError('trial allocation')
def init():
    OUT.mkdir(exist_ok=False)
    for p in ['tmp','cache','logs']:(GEN/p).mkdir(parents=True)
    put('CLOCK_BASE.json',dict(start_utc=START.isoformat(),initial_seconds=(now()-START).total_seconds(),monotonic_ns=time.monotonic_ns(),rule='max UTC elapsed and persistent monotonic+initial charge; owner-declared never-sleep Mac'))
    put('SCOPE.json',dict(task='Finish mixing dial',total_cap_seconds=10800,stage_caps_seconds=[1500,1800,4500,2400],delivery_reserve_seconds=600,raw_Eye_access=False,Eye_scalar_access='Only published STAGE1 scalar fields;155.447 primary. New transition/gap Eye values are not authorized and cannot be derived from saved target arrays.',retired_analyses=False,agents=0,workers='one single-thread node child plus controller',historical_pins=json.loads((OLD/'PROTOCOL.json').read_text())['historical_pins']+[pin('results/mixing_dial_flatness_20261029/'+n) for n in ['PROTOCOL.json','STAGE1.json','SWEEP.json','CONFIRM.json','VALIDATION.json']],owned_paths=['scripts/mixing_dial_confirmation_20261029*','results/mixing_dial_confirmation_20261029/','notes/MIXING_DIAL_CONFIRMATION_20261029.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research-map.html']))
    clock('initial scope checkpoint')
def audit():
    deadline=begin('Stage0',1500)
    cohorts=[dict(name=n,path='results/mixing_dial_flatness_20261029/generated/'+n+'_packets.jsonl') for n in ['stage1','sweep']]
    provenance=generate('audit',cohorts,deadline,'audit')
    comparisons=[];witness=[];stats={};group_provenance=[]
    old_sweep=json.loads((OLD/'SWEEP.json').read_text());old_stage=json.loads((OLD/'STAGE1.json').read_text())
    for cohort in cohorts:
        rows=[json.loads(x) for x in (ROOT/cohort['path']).read_text().splitlines()]
        for m in dict.fromkeys(p['m'] for p in rows):
            group=[p for p in rows if p['m']==m];rr=[features(p,False) for p in group];stats[cohort['name'],str(m)]=rr
            pp=[p for p in provenance if p['cohort']==cohort['name'] and p['m']==m]
            assert len(pp)==len(group)==len({p['trial'] for p in pp})==len({p['key_hash'] for p in pp})
            group_provenance.append(dict(cohort=cohort['name'],m=m,n=len(pp),trial_min=min(p['trial'] for p in pp),trial_max=max(p['trial'] for p in pp),unique_key_hashes=len({p['key_hash'] for p in pp}),trial_ids_sha=hashlib.sha256(json.dumps([p['trial'] for p in pp]).encode()).hexdigest(),key_hashes_sha=hashlib.sha256(json.dumps([p['key_hash'] for p in pp]).encode()).hexdigest()))
            for key in ['flatness','b','c','bc']:
                values=[r[key] for r in rr];ss=summary(values)
                expected=next(r for r in old_sweep['rows'] if r['m']==m)[key] if cohort['name']=='sweep' else next(r for r in old_stage['ranks'] if r['m']==m and r['stat']==key)
                ok=ss['median']==expected['median'] and ss['central90']==expected['central90'];assert ok,(cohort,m,key)
                comparisons.append(dict(cohort=cohort['name'],m=m,stat=key,**ss,reproduces=ok))
                for quantile,at in [('median',.5),('lower',.05),('upper',.95)]:
                    value=qvalue(values,at)
                    if any(abs(value-v)<.0005 for v in [110.904,80.774,61.824]):
                        i=values.index(value);s=group[i]['S'];mask=group[i]['repeat_mask'];counts=np.zeros(83,dtype=np.int64)
                        for b,(body,o) in enumerate(zip(s,OPEN)):
                            counts+=np.bincount([x for t,x in enumerate(body) if (key=='flatness' or key=='b' and t>=o or key=='c' and not mask[b][t] or key=='bc' and t>=o and not mask[b][t])],minlength=83)
                        witness.append(dict(cohort=cohort['name'],m=m,stat=key,quantile=quantile,value=value,trial=group[i]['trial'],key_hash=pp[i]['key_hash'],N=int(sum(counts)),sum_count_squares=int(counts@counts)))
    sweep=[dict(m=m,**summary([r['flatness'] for r in stats['sweep',str(m)]])) for m in [1,2,4,8,16,32,'full']]
    star=min(sweep,key=lambda r:abs(r['median']-155.447))['m'];contain=[r['m'] for r in sweep if r['central90'][0]<=155.447<=r['central90'][1]]
    assert star==old_sweep['m_star'] and contain==old_sweep['containing']
    assert len({p['key_hash'] for p in provenance})==len(provenance)
    put('AUDIT.json',dict(verdict='PASS',packets=len(provenance),unique_key_hashes=len(provenance),physical_reencryptions=len(provenance),cohorts=group_provenance,comparisons=comparisons,coincidence_witnesses=witness,explanation='Integer count-square numerator on a discrete Pearson lattice.83/N is an algebraic lattice spacing; fixed-N integer count squares have fixed parity, so realized differences are multiples of166/N. Separate counts/keys can yield equal statistics; bc can have variable N.',m_star=star,containing=contain,sweep=sweep,seconds=1500-remaining(deadline)))
    clock('Stage0 checkpoint PASS')
def freeze():
    clock('Stage1 before freeze')
    star=read('AUDIT.json')['m_star'];assert read('AUDIT.json')['verdict']=='PASS'
    cells=[4,star,16,'full'];assert len(set(cells))==4
    old=json.loads((OLD/'PROTOCOL.json').read_text())
    protocol=dict(task='Synthetic mixing dial confirmation',frozen_utc=now().isoformat(),source='totalEye: remove the zero-optional rejection only; same book/background/motif/optional membership/positions/forced-position RNG laws. Four forced copies at lags30/35 in every draw. No rejection/replacement/selection.',sampler_diff='Retain the independently drawn motif even when events=[]; insert four forced copies. Successful old draws exactly preserved. Sensitivity only changes nominal optional membership.',source_books=old['source']['books'],key=old['key'],cells=cells,packing=dict(trials=list(range(29000000,29010000)),forced_zero_trials=list(range(29100000,29100020)),encrypted_spots=64,equivalence_trials=list(range(29110000,29111010)),rule='10000/10000 packable,all9books/bothlanguages,fourforcedcopies,every64encryptedspotnodoubles; >=20zeros natural+separate forced; first1000old-successful draws >=99%identical, otherwise stop'),confirm_trials=[balanced(29200000+i*10000,400) for i in range(4)],sensitivity=[dict(m=m,membership=p,trials=balanced(29300000+(2*i+j)*10000,128)) for i,m in enumerate([star,'full']) for j,p in enumerate([.3,.9])],pilot_trials=[dict(m=m,trials=balanced(29400000+i*10000,64)) for i,m in enumerate([2,'full'])],order='Per index rotate cell/arm order; EN/FI alternate within each cell. Disjoint trial sets; no replacement. Trial modulo9 chooses one pinned book.',primary=dict(eye=155.447,rank='inclusive <= and >=;two-sided min(1,2*(1+min(tails))/(n+1));Bonferroni4',floor=8/401,reading='full mixing rejected iff full corrected p<.05; m compatible iff corrected p>=.05. Prior-conditional predictive checks, not family-wide exclusions.'),secondary='Descriptive b=no-openings;bc=no-openings-or-own-frozen-detector-repeat-endpoints;rawEW/cleanEW Spearman label-count correlation. Quantiles inverseempiricalCDF ceil(p*n)-1,lower median. No multiplicity claims.',second_order=dict(features=['transition','gap_mean','gap_q90','EW'],transition='83x82offdiagonal Pearson adjacent ordered-pair counts,both positions after opening,within body only',gaps='distances to prior same label within each opening-trimmed body;ignore first occurrences;mean and inverseCDF90thpercentile',EW='Spearman83 label counts east/west after opening removal',pilot='64independentm2vs64full;MWtwo-sidedasymptotic,tie/continuity correction;p<.01 per feature. No failed feature full study.',reading='Passing features only: Eye must be inside per-cell central90 for all passing features; report discrete intersection, not a confidence interval.',Eye_limit='Only already-published scalar fields in old STAGE1. New transition/gap Eye statistics unavailable under user input restriction. Do not read any Eye arrays,even cached. Report partial intersection separately; full joint range unavailable if any passingfeature lacks Eye scalar.'),stops='Any generation job failure stops that stage,no repair/replacement. Stages independently checkpoint.3h total including closeout;600s reserve.',code=[pin('scripts/mixing_dial_confirmation_20261029.cjs'),pin('scripts/mixing_dial_confirmation_20261029.py')],historical_pins=read('SCOPE.json')['historical_pins'])
    for p in protocol['source_books']:assert pin(p['path'])=={k:p[k] for k in ['path','bytes','sha256']}
    put('PROTOCOL.json',protocol);(OUT/'PROTOCOL.sha256').write_text(pin('results/mixing_dial_confirmation_20261029/PROTOCOL.json')['sha256']+'\n')
    clock('Stage1 protocol frozen checkpoint')
def verify():
    assert pin('results/mixing_dial_confirmation_20261029/PROTOCOL.json')['sha256']==(OUT/'PROTOCOL.sha256').read_text().strip()
    for p in read('PROTOCOL.json')['historical_pins']+read('PROTOCOL.json')['code']:assert pin(p['path'])==p,p['path']
def packing():
    verify();deadline=begin('Stage1 packing',1800);p=read('PROTOCOL.json')['packing']
    jobs=[dict(trial=t,encrypt=i<64,m=8) for i,t in enumerate(p['trials'])]+[dict(trial=t,force_zero=True,label='forced-zero subpilot',encrypt=False) for t in p['forced_zero_trials']]
    rows=generate('packing',jobs,deadline,'packing');natural=rows[:10000];forced=rows[10000:]
    assert all(r['status']=='ok' and r['forced_copies']==4 for r in rows)
    assert len({r['book']['id'] for r in natural})==9 and {r['book']['language'] for r in natural}=={'en','fi'}
    eq=generate('equivalence',[dict(trial=t) for t in p['equivalence_trials']],deadline,'equivalence');success=[r for r in eq if r['old_status']=='ok'][:1000]
    assert len(success)==1000 and sum(r['equal'] for r in success)>=990
    put('PACKING.json',dict(status='PASS',natural_draws=10000,packable=sum(r['status']=='ok' for r in natural),natural_zero_optional=sum(r['optional_count']==0 for r in natural),forced_zero_draws=len(forced),forced_zero_packable=len(forced),forced_copies_every_packet=True,book_counts=dict(Counter(str(r['book']['id']) for r in natural)),language_counts=dict(Counter(r['book']['language'] for r in natural)),encrypted_spots=64,adjacent_doubles=0,old_success_comparisons=1000,identical_plaintexts=sum(r['equal'] for r in success),boundary_draws_in_equivalence=sum(r['old_status']!='ok' for r in eq),seconds=1800-remaining(deadline)))
    clock('Stage1 checkpoint PASS')
def interleave(arms):
    jobs=[]
    for i in range(len(arms[0]['trials'])):
        for j in range(len(arms)):
            arm=arms[(i+j)%len(arms)];jobs.append({k:v for k,v in arm.items() if k!='trials'}|dict(trial=arm['trials'][i]))
    return jobs
def cohort_summary(rows):
    return {k:summary([r[k] for r in rows]) for k in ['flatness','b','bc','rho_flatness','rho_bc']}
def confirm():
    verify();assert read('PACKING.json')['status']=='PASS';deadline=begin('Stage2',4500);p=read('PROTOCOL.json')
    jobs=interleave([dict(cell=i,m=m,trials=t) for i,(m,t) in enumerate(zip(p['cells'],p['confirm_trials']))]);packets=generate('confirm',jobs,deadline,'generate')
    rows=[{k:v for k,v in r.items() if k not in ['S','repeat_mask']}|features(r,False) for r in packets]
    (GEN/'confirm_statistics.json').write_text(json.dumps(rows)+'\n');results=[]
    for i,m in enumerate(p['cells']):
        rr=[r for r in rows if r['cell']==i];r=rank([r['flatness'] for r in rr],155.447)
        results.append(dict(cell=i,m=m,**r,corrected_p=min(1.,4*r['raw_p']),compatible=min(1.,4*r['raw_p'])>=.05,secondary=cohort_summary(rr),languages=dict(Counter(r['book']['language'] for r in rr)),books=dict(Counter(str(r['book']['id']) for r in rr))))
    put('CONFIRM.json',dict(status='COMPLETE',rows=results,n=len(rows),floor=8/401,full_mixing_rejected=results[-1]['corrected_p']<.05,compatible=[r['m'] for r in results if r['compatible']],seconds=4500-remaining(deadline)))
    clock('Stage2 main checkpoint')
    sens=generate('sensitivity',interleave(p['sensitivity']),deadline,'generate');sr=[{k:v for k,v in r.items() if k not in ['S','repeat_mask']}|features(r,False) for r in sens]
    (GEN/'sensitivity_statistics.json').write_text(json.dumps(sr)+'\n')
    put('SENSITIVITY.json',dict(status='COMPLETE',n=len(sr),descriptive=True,rows=[dict(m=a['m'],membership=a['membership'],**cohort_summary([r for r in sr if r['m']==a['m'] and r['membership']==a['membership']])) for a in p['sensitivity']]))
    clock('Stage2 sensitivity checkpoint')
def second_order():
    verify();assert read('CONFIRM.json')['status']=='COMPLETE';deadline=begin('Stage3',2400);p=read('PROTOCOL.json')
    packets=generate('second_pilot',interleave(p['pilot_trials']),deadline,'generate');stats=[dict(trial=r['trial'],m=r['m'],**features(r)) for r in packets];keys=p['second_order']['features'];pilot=[]
    for k in keys:
        a=[r[k] for r in stats if r['m']==2];b=[r[k] for r in stats if r['m']=='full'];pv=float(mannwhitneyu(a,b,alternative='two-sided',method='asymptotic',use_continuity=True).pvalue)
        pilot.append(dict(feature=k,p=pv,passes=pv<.01,m2=summary(a),full=summary(b)))
    (GEN/'second_pilot_statistics.json').write_text(json.dumps(stats)+'\n');passed=[r['feature'] for r in pilot if r['passes']]
    put('SECOND_PILOT.json',dict(status='PASS' if passed else 'STOP_NO_POWER',n=128,rows=pilot,passing=passed))
    clock('Stage3 pilot checkpoint')
    if not passed:return
    old=json.loads((OLD/'STAGE1.json').read_text())
    # Only scalar fields published by frozen Stage1; no target arrays are opened.
    eye={'EW':None};out=[];missing=[]
    for k in passed:
        if eye.get(k) is None:missing.append(k)
    # The published raw and union-clean E/W values are available, but an
    # opening-only E/W scalar was not published: do not substitute another mask.
    source=[json.loads(x) for x in (GEN/'confirm_packets.jsonl').read_text().splitlines()]
    for i,m in enumerate(p['cells']):
        ss=[features(r) for r in source if r['cell']==i]
        for k in passed:
            vals=[r[k] for r in ss];out.append(dict(m=m,feature=k,**summary(vals),eye=eye.get(k),eye_rank=None if eye.get(k) is None else rank(vals,eye[k])))
    available=[k for k in passed if k not in missing]
    compatible=[m for m in p['cells'] if all(next(r for r in out if r['m']==m and r['feature']==k)['central90'][0]<=eye[k]<=next(r for r in out if r['m']==m and r['feature']==k)['central90'][1] for k in available)] if available else None
    put('SECOND_ORDER.json',dict(status='PARTIAL_EYE_SCALARS_UNAVAILABLE' if missing else 'COMPLETE',pilot_passed=passed,rows=out,missing_Eye_features=missing,available_feature_intersection=compatible,joint_m_range=None if missing else compatible,limitation='User permits only already-published Eye scalar inputs. Transition,within-body previous-gap,and opening-onlyEW scalars were not published. No target arrays opened; no substitute-mask or invented rank.',published_raw_EW=old['eye']['persistence']['all']['EW']['rho'],published_clean_EW=old['eye']['persistence']['bc']['EW']['rho']))
    clock('Stage3 checkpoint')
if __name__=='__main__':
    command=sys.argv[1]
    try:globals()[command]()
    except Exception as e:
        if OUT.exists():put('FAILURE_'+command+'.json',dict(utc=now().isoformat(),error=repr(e)));clock(command+' FAILURE checkpoint')
        raise
