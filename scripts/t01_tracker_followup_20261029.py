"""Synthetic stages and frozen, conditional, single-feature Eye experiment."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k]='1'
import sys
sys.dont_write_bytecode=True
import datetime as dt, hashlib, json, math, pathlib, subprocess, time
import numpy as np
from scipy.stats import fisher_exact, binom, binomtest, mannwhitneyu
import marathon7_20261029 as old
from t01_tracker_feature_20261029 import feature
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=ROOT/'results/t01_tracker_followup_20261029';GEN=OUT/'generated'
VARIANTS=['T_v2','T_v4','T01','T_v16','T_no_steal','T_no_amp','T_no_space']
STRUCT=['passages','extras','max_offsets','closures','noncommuting','triangle_agreements']
CARD=json.loads((ROOT/'results/marathon7_20261029/FINGERPRINT_CARD.json').read_text())
THRESH={c['name']:c['threshold'] for c in CARD['items'] if c['type']=='structure'}
def now():return dt.datetime.now(dt.timezone.utc)
def put(n,x):
    (OUT/n).write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(n):return json.loads((OUT/n).read_text())
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def pin(p):return {'path':str(p),'sha256':sha(ROOT/p),'bytes':(ROOT/p).stat().st_size}
def clock(stage):
    b=read('CLOCK_BASE.json');u=(now()-dt.datetime.fromisoformat(b['start_utc'])).total_seconds();m=b['initial_seconds']+(time.monotonic_ns()-b['monotonic_ns'])/1e9
    q=dict(stage=stage,utc=now().isoformat(),utc_seconds=u,venv_monotonic_seconds=m,charged_seconds=max(u,m),remaining_seconds=10800-max(u,m),interpreter=sys.executable)
    with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    if max(u,m)>10800:raise RuntimeError('total time limit')
    return q['charged_seconds']
def env():return dict(os.environ,TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',PYTHONDONTWRITEBYTECODE='1')
def frozen():
    p=read('PROTOCOL.json')
    for q in p['pins']:assert pin(q['path'])==q
    return p
def freeze():
    clock('before initial protocol')
    names=['scripts/mixing_dial_confirmation_20261029.cjs','scripts/marathon7_encoders_20261029.cjs','scripts/marathon7_20261029.cpp','scripts/repetition_counter_20261029.cpp','scripts/isomorph_selection_matched_20261028.cjs','scripts/t01_tracker_followup_20261029.cjs','results/marathon7_20261029/FINGERPRINT_CARD.json']
    audit=json.loads((ROOT/'results/marathon7_20261029/SOURCE_AUDIT.json').read_text())
    for q in audit['source_books']:
        p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/q['path'];assert p.stat().st_size==q['bytes'] and sha(p)==q['sha256']
    p=dict(frozen_utc=now().isoformat(),launch_commit='e641296a1b8c3295dc447328e1467487453672b7',task='T01 tracker follow-up',owned_paths=['scripts/t01_tracker*','notes/T01_TRACKER_FOLLOWUP_20261029.md','results/t01_tracker_followup_20261029/','notes/IDEAS.md','data/research-map.json','research-map.html'],source_books=audit['source_books'],data_root_read_only='/Users/vycdev/code/NoitaEyePuzzle',sampler='unchanged step76 totalEye(trial,.6); fresh balanced trials; no outcome-based packet replacement',pins=[pin(s) for s in names],variants=VARIANTS,variant_definitions={'T_v2/v4/v16':'same T01 key and initialization with V=2/4/16','T_no_steal':'space also replaces t mod8; amplitude release retained','T_no_amp':'all energy weights1, ignoring stored amplitude; other updates unchanged','T_no_space':'space treated as ordinary letter (cyclic replacement, amplitude1+a mod7)'},stages={'2':{'pilot_n':32,'pilot_base':34000000,'tests':'two-sided Fisher, variants x6items x2controls Bonferroni84; compare each variant with paired-source T01 and shuffled outputs; proceed if any corrected p<.05','main_n':128,'main_base':34100000},'3':{'n':64,'base':34200000,'laws':['T01','full','m8'],'power':'exact unconditional binomial power at n400 each; observed64plant success proportions treated as plug-in truth; two-sided Fisher alpha .05/6 per item; >=.8 on any item triggers Stage4'},'4':{'n':400,'base':34300000,'laws':['T01','full','m8','G02'],'balance':'200EN/200FI, same source trials across all laws','primary':'T01 joint all-six threshold success rate > full, one-sided Fisher at .05, sole primary','secondary':'six per-item two-sided Fisher tests Bonferroni6; paired discordance/McNemar descriptive','scalar_ranks':'inclusive add-one two-sided ranks, 2min(1+#<=,1+#>=)/(n+1); Bonferroni4 laws per item; floor8/401=.0199501; different items descriptive','structure_rule':'ceil(.1*n) per card item; triangle requires zero timed failures; joint success requires all six thresholds'}},counter='unchanged length8 lexical exact counter;3s/packet cap; capped closures unknown, never silently counted as failure; joint outcome known if lower bound reaches threshold or another item fails',stage5='One mechanism-derived deterministic feature; exact definition/code hash/reference size frozen in separate protocol before synthetic pilot and any Eye read; pilot failure forbids Eye access',scope='Synthetic only stages1-4. No key/plaintext inference or recovery-gate credit. All-nine fingerprint historically exposed; no fresh target claim.',workers='sequential controller plus one single-threaded Node or native child; numerical pools1; max6 total')
    put('PROTOCOL.json',p);(OUT/'PROTOCOL.sha256').write_text(sha(OUT/'PROTOCOL.json')+'\n')
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/marathon7_20261029.cpp'),'-o',str(GEN/'build/fingerprint')],env=env(),check=True)
    clock('initial protocol/build checkpoint')
def hits(r,k):
    if k=='closures' and r[k] is None:return True if r.get('closure_certificate_lower_bound',0)>=THRESH[k] else None
    return r[k]>=THRESH[k] and (k!='triangle_agreements' or r['triangle_failures']==0)
def joint(r):
    h=[hits(r,k) for k in STRUCT]
    return False if False in h else None if None in h else True
def summarize(rows):
    result=[]
    for c in CARD['items']:
        k=c['name'];a=[r[k] for r in rows];n=len(a)
        if c['type']=='scalar':
            b=old.interval(a);lo=(1+sum(v<=c['eye'] for v in a))/(n+1);hi=(1+sum(v>=c['eye'] for v in a))/(n+1)
            result.append(dict(item=k,central95=b,eye=c['eye'],rank_le=sum(v<=c['eye'] for v in a),rank_ge=sum(v>=c['eye'] for v in a),raw_p=min(1,2*min(lo,hi)),corrected_4laws_p=min(1,8*min(lo,hi)),passes=b[0]<=c['eye']<=b[1]))
        elif c['type']=='hard':result.append(dict(item=k,total=sum(a),passes=sum(a)==0))
        else:
            h=[hits(r,k) for r in rows];ntrue=h.count(True);unknown=h.count(None)
            result.append(dict(item=k,hits=ntrue,unknown=unknown,n=n,eye=THRESH[k],passes=ntrue>=math.ceil(.1*n),possible_pass=ntrue+unknown>=math.ceil(.1*n)))
    j=[joint(r) for r in rows]
    return dict(n=len(rows),items=result,joint_hits=j.count(True),joint_unknown=j.count(None),roundtrips=sum(r['roundtrip'] for r in rows),counter_caps=sum(r['counter_status']!='ok' for r in rows),languages={l:sum(r['language']==l for r in rows) for l in ['en','fi']})
def cohort(label,ids,n,base):
    frozen();clock('before '+label)
    jobs=[dict(id=id,trial=t) for t in old.balanced(base,n) for id in ids]
    spec=GEN/(label+'_jobs.json');dest=GEN/(label+'_packets.jsonl');spec.write_text(json.dumps(jobs))
    left=10800-clock(label+' generation launch')-600;seconds=min(left,2400)
    assert seconds>30
    with (GEN/'logs'/(label+'.log')).open('w') as f:
        subprocess.run(old.NODE+[str(ROOT/'scripts/t01_tracker_followup_20261029.cjs'),str(spec),str(dest),str(time.time()+seconds)],cwd=ROOT,env=env(),stdout=f,stderr=subprocess.STDOUT,timeout=seconds,check=True)
    packets=[json.loads(l) for l in dest.read_text().splitlines()];assert len(packets)==len(jobs)
    text=''.join('9\n'+'\n'.join(str(len(s))+' '+' '.join(map(str,s)) for s in p['S'])+'\n' for p in packets)
    clock(label+' before native counting')
    run=subprocess.run([str(GEN/'build/fingerprint')],input=text,text=True,capture_output=True,env=env(),timeout=min(2400,10800-clock(label+' native launch')-500),check=True)
    native=[json.loads(l) for l in run.stdout.splitlines()];assert len(native)==len(packets)
    rows=[]
    for p,c in zip(packets,native):
        assert c['passages']==len(p['H'])
        r={k:v for k,v in p.items() if k not in ['S','H']};r.update(old.stats(p['S'],p['H']));r.update(c);r['feature']=feature(p['H'],p['S']);rows.append(r)
    for t in old.balanced(base,n):assert len({r['source_sha'] for r in rows if r['trial']==t})==1
    (GEN/(label+'_rows.json')).write_text(json.dumps(rows)+'\n')
    clock(label+' checkpoint');return rows
def stage2():
    clock('Stage2 start');pilot=cohort('ablation_pilot',VARIANTS+['shuffled'],32,34000000);tests=[];survive=[]
    for id in VARIANTS:
        a=[r for r in pilot if r['id']==id];tt=[]
        for k in STRUCT:
            for ctrl in ['T01','shuffled']:
                b=[r for r in pilot if r['id']==ctrl];ah=[hits(r,k) for r in a];bh=[hits(r,k) for r in b]
                valid=None not in ah+bh;pv=float(fisher_exact([[ah.count(True),ah.count(False)],[bh.count(True),bh.count(False)]],alternative='two-sided').pvalue) if valid else None
                tt.append(dict(item=k,control=ctrl,success_a=ah.count(True),success_b=bh.count(True),raw_p=pv,corrected_p=min(1,84*pv) if valid else None))
        passed=any(t['corrected_p'] is not None and t['corrected_p']<.05 for t in tt)
        tests.append(dict(id=id,pilot_pass=passed,card=summarize(a),tests=tt))
        if passed:survive.append(id)
    put('ABLATION_PILOT.json',dict(status='COMPLETE',multiplicity=84,rows=tests,survivors=survive,shuffled=summarize([r for r in pilot if r['id']=='shuffled'])))
    if survive:
        rows=cohort('ablation_main',survive,128,34100000)
        put('ABLATIONS.json',dict(status='COMPLETE',rows=[dict(id=id,card=summarize([r for r in rows if r['id']==id])) for id in survive]))
    else:put('ABLATIONS.json',dict(status='NOT_RUN',reason='no pilot survivor'))
    clock('Stage2 complete checkpoint')
def exact_power(pa,pb,n=400,alpha=.05/6):
    # Build rejection set once via hypergeometric probability ordering (Fisher).
    cache=GEN/f'fisher_reject_{n}.npy'
    if cache.exists():reject=np.load(cache)
    else:
        from scipy.stats import hypergeom
        reject=np.zeros((n+1,n+1),dtype=bool)
        for s in range(2*n+1):
            xs=np.arange(max(0,s-n),min(n,s)+1);pm=hypergeom.pmf(xs,2*n,s,n)
            order=np.argsort(pm);cum=np.cumsum(pm[order]);pvals=np.empty(len(xs))
            sortedp=pm[order]
            for j,v in enumerate(pm):pvals[j]=cum[np.searchsorted(sortedp,v*(1+1e-12),side='right')-1]
            reject[xs,s-xs]=pvals<=alpha
        np.save(cache,reject)
    return float(binom.pmf(np.arange(n+1),n,pa)@reject@binom.pmf(np.arange(n+1),n,pb))
def stage3():
    clock('Stage3 start');rows=cohort('confirmation_pilot',['T01','full','m8'],64,34200000);tests=[]
    for k in STRUCT:
        a=[hits(r,k) for r in rows if r['id']=='T01'];b=[hits(r,k) for r in rows if r['id']=='full'];valid=None not in a+b
        power=exact_power(a.count(True)/64,b.count(True)/64) if valid else None
        paired_power=None;paired_lower=None;table=None
        if valid:
            table=[sum(x==u and y==v for x,y in zip(a,b)) for u,v in [(False,False),(False,True),(True,False),(True,True)]]
            rng=np.random.default_rng(202610299789+STRUCT.index(k));draws=rng.multinomial(400,np.array(table)/64,size=100000)
            reject=np.load(GEN/'fisher_reject_400.npy');flag=reject[draws[:,2]+draws[:,3],draws[:,1]+draws[:,3]]
            paired_power=float(flag.mean());z=2.5758293035489004;m=len(flag)
            paired_lower=(paired_power+z*z/(2*m)-z*math.sqrt(paired_power*(1-paired_power)/m+z*z/(4*m*m)))/(1+z*z/m)
        tests.append(dict(item=k,T01_hits=a.count(True),full_hits=b.count(True),n=64,power_at_400=power,paired_pilot_table_00_01_10_11=table,paired_plugin_MC_power=paired_power,paired_power_99percent_Wilson_lower=paired_lower))
    passed=any(q['power_at_400'] is not None and q['power_at_400']>=.8 and q['paired_power_99percent_Wilson_lower']>=.8 for q in tests)
    put('CONFIRMATION_POWER.json',dict(status='PASS' if passed else 'FAIL_STOP_STAGE4',method='Exact unconditional independent-binomial plug-in power of two-sided Fisher with Bonferroni6; additionally100000 paired multinomial resamples of the observed64source pairs must have99%Wilson lower>=80%. Technical supplement frozen before any Stage3plants. Pilot-distribution estimates are not population guarantees.',rows=tests,cohorts={id:summarize([r for r in rows if r['id']==id]) for id in ['T01','full','m8']}))
    clock('Stage3 complete checkpoint')
def stage4():
    clock('Stage4 start')
    if read('CONFIRMATION_POWER.json')['status']!='PASS':
        put('CONFIRMATION.json',dict(status='NOT_RUN',reason='Stage3 power below80% for all6items'));clock('Stage4 skipped checkpoint');return
    rows=cohort('confirmation',['T01','full','m8','G02'],400,34300000)
    cohorts={id:summarize([r for r in rows if r['id']==id]) for id in ['T01','full','m8','G02']};tests=[]
    for k in STRUCT+['joint']:
        a=[r for r in rows if r['id']=='T01'];b=[r for r in rows if r['id']=='full'];ah=[joint(r) if k=='joint' else hits(r,k) for r in a];bh=[joint(r) if k=='joint' else hits(r,k) for r in b]
        valid=None not in ah+bh;pv=float(fisher_exact([[ah.count(True),ah.count(False)],[bh.count(True),bh.count(False)]],alternative='greater' if k=='joint' else 'two-sided').pvalue) if valid else None
        discord=[sum(x is True and y is False for x,y in zip(ah,bh)),sum(x is False and y is True for x,y in zip(ah,bh))]
        paired_p=float(binomtest(discord[0],sum(discord),.5,alternative='greater' if k=='joint' else 'two-sided').pvalue) if valid and sum(discord) else 1. if valid else None
        tests.append(dict(item=k,T01_hits=ah.count(True),full_hits=bh.count(True),T01_unknown=ah.count(None),full_unknown=bh.count(None),raw_p=pv,corrected_p=pv if k=='joint' else min(1,6*pv) if pv is not None else None,alternative='greater' if k=='joint' else 'two-sided',paired_discordance=discord,paired_sign_descriptive_p=paired_p))
    put('CONFIRMATION.json',dict(status='COMPLETE',cohorts=cohorts,tests=tests,scalar_corrected_floor=8/401,structure_frequency_floor='Fisher exact discrete floor depends on margins; no empirical-rank significance assigned to threshold frequencies',paired_sources=True))
    clock('Stage4 complete checkpoint')
def freeze5():
    clock('before Stage5 feature freeze; no Eye access')
    p=dict(frozen_utc=now().isoformat(),feature='Tail-map coincidence-triggered disagreements',definition='Run unchanged iteration58 detector on c1 bodies. For each canonical passage discard its first8aligned positions, build its remaining partial bijection. For every unordered pair of these maps, if any common-domain label has the same nonidentity image in both, add the number of common-domain labels whose images disagree. Sum, with no normalization. Lower values predicted for T01.',motivation='Conditional same-voice-state phase law gives powers of one common83cycle; shared arrow then forces equal power. First8positions removed because8ordinary notes overwrite the voices. Spaces and incidental isomorphs can defeat the condition, hence powered pilot required.',pins=[pin('scripts/t01_tracker_feature_20261029.py'),pin('scripts/isomorph_selection_matched_20261028.cjs')],pilot=dict(n=64,base=34400000,laws=['T01','full','m8'],rule='At least80% plug-in probability for an independent T01 packet to reject full via a two-sided inclusive add-one rank with Bonferroni3 at planned512reference packets. Exact binomial integration over reference draws from frozen64-plant empirical distributions. Reverse direction and two-sample separation reported descriptively. If less80%, no Eye read/value.',limitation='Pilot estimated distributions supply plug-in power, not a population guarantee.'),reference=dict(n=512,base=34500000,laws=['T01','full','m8'],balance='256EN/256FI; paired source trials; fresh disjoint from pilot',test='inclusive add-one two-sided ranks versus each law, Bonferroni3 across laws; report all3; corrected floor6/513',corrected_floor=6/513),target=dict(path='data/derived/messages.json',names=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],indexing='drop c0, all c1bodies; one read after successful power gate and completed references',operations='only detector and this single statistic; no scalar adapter/counter/fit/hash of raw Eye input; seal scalar immediately, no rerun'),prior_exposure='All9messages and fingerprint exposed historically; Stage1-4synthetic only this run. Existing map facts known. No fresh/unexposed target claim.')
    put('FEATURE_PROTOCOL.json',p);(OUT/'FEATURE_PROTOCOL.sha256').write_text(sha(OUT/'FEATURE_PROTOCOL.json')+'\n');clock('Stage5 feature frozen checkpoint')
def stage5():
    clock('Stage5 start')
    p=read('FEATURE_PROTOCOL.json');assert sha(OUT/'FEATURE_PROTOCOL.json')==(OUT/'FEATURE_PROTOCOL.sha256').read_text().strip()
    for q in p['pins']:assert pin(q['path'])==q
    rows=cohort('feature_pilot',['T01','full','m8'],64,34400000)
    groups={id:[r['feature'] for r in rows if r['id']==id] for id in ['T01','full','m8']}
    # 6*(1+k)/(512+1) < .05. Integrate empirical reference draws exactly.
    limit=max(k for k in range(513) if 6*(1+k)/513<.05)
    def power(target,reference,lower):
        return float(np.mean([binom.cdf(limit,512,sum((y<=x if lower else y>=x) for y in reference)/len(reference)) for x in target]))
    forward=power(groups['T01'],groups['full'],True);reverse=power(groups['full'],groups['T01'],False)
    result=dict(status='PASS' if forward>=.8 else 'FAIL_NO_EYE',feature_code_sha256=sha(ROOT/'scripts/t01_tracker_feature_20261029.py'),n_per_law=64,planned_reference_n=512,corrected_floor=6/513,rank_rejection_count_limit=limit,plugin_power_T01_against_full=forward,plugin_power_full_against_T01=reverse,distributions={id:dict(values=a,median=float(np.median(a)),range=[min(a),max(a)]) for id,a in groups.items()},mann_whitney_two_sided_p=float(mannwhitneyu(groups['T01'],groups['full'],alternative='two-sided').pvalue))
    put('FEATURE_POWER.json',result)
    if forward<.8:
        put('FEATURE_RESULT.json',dict(status='NOT_COMPUTED',reason='Frozen packet-level power pilot below80%; no Eye input read or new Eye value computed',power=forward));clock('Stage5 failed power; no Eye access checkpoint');return
    refs=cohort('feature_reference',['T01','full','m8'],512,34500000)
    # Target adapter is a separate process and imports no synthetic source/scalar collectors.
    clock('Stage5 before single authorized Eye feature access')
    subprocess.run(old.NODE+[str(ROOT/'scripts/t01_tracker_eye_feature_20261029.cjs'),str(GEN/'eye_feature_packet.json')],cwd=ROOT,env=env(),check=True,timeout=60)
    data=json.loads((GEN/'eye_feature_packet.json').read_text());value=feature(data['H'],data['S'])
    put('EYE_FEATURE_SEALED.json',dict(utc=now().isoformat(),value=value,feature_code_sha256=sha(ROOT/'scripts/t01_tracker_feature_20261029.py'),Eye_reads=1))
    tests=[]
    for id in ['T01','full','m8']:
        a=[r['feature'] for r in refs if r['id']==id];le=sum(x<=value for x in a);ge=sum(x>=value for x in a);pv=min(1,2*(1+min(le,ge))/513)
        tests.append(dict(id=id,n=512,Eye_value=value,le=le,ge=ge,raw_p=pv,corrected_p=min(1,3*pv)))
    put('FEATURE_RESULT.json',dict(status='COMPLETE',value=value,tests=tests,corrected_floor=6/513));clock('Stage5 complete checkpoint')
if __name__=='__main__':globals()[sys.argv[1]]()
