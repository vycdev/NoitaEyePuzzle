"""Step149 staged frozen discriminator. Single awaited Node worker, one numerical thread."""
import os
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
          'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[k]='1'
import datetime as dt
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
from pathlib import Path
sys.dont_write_bytecode=True
from statistic import score, MASK, GROUPS, LENGTHS, TIE_RULE
from precheck import OUT, ROOT, START, checkpoint, pin, TAU

G=OUT/'generated'
HB=Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/static_bias_redteam_completion_20261029')

def read(name):return json.loads((OUT/name).read_text())
def save(name,z):
    with (OUT/name).open('x') as f:f.write(json.dumps(z,indent=2,allow_nan=False)+'\n')
def rows(path):return [json.loads(s) for s in Path(path).open() if s.strip()]
def env():
    e=os.environ.copy()
    e.update(NOITA_DATA_ROOT='/Users/vycdev/code/NoitaEyePuzzle',
             PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    return e
def worker(mode,src,dst):
    checkpoint(mode+'_worker_before')
    with (G/(dst.name+'.log')).open('x') as log:
        # nice may be denied in this sandbox: inherited priority is then used.
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OUT/'worker.cjs'),
                        mode,str(src),str(dst),str(START.timestamp()+9600)],
                       cwd=ROOT,env=env(),stdout=log,stderr=log,check=True,timeout=1800)
    checkpoint(mode+'_worker_after')
def balanced(base,n,en=None):
    target=n//2 if en is None else en
    a,b=[],[]
    while len(a)<target or len(b)<n-target:
        dest=a if base%9<3 else b
        cap=target if base%9<3 else n-target
        if len(dest)<cap:dest.append(base)
        base+=1
    return [z for pair in zip(a,b) for z in pair]+a[len(b):]+b[len(a):]
def cohort(stage,family,source,base,n,en=None):
    return [dict(stage=stage,family=family,source=source,trial=t)
            for t in balanced(base,n,en)]
def freeze():
    checkpoint('protocol_before')
    assert read('PRECHECK.json')['passed']
    worker('pins',G/'unused',G/'import_paths.json')
    paths=rows(G/'import_paths.json') if False else json.loads((G/'import_paths.json').read_text())['files']
    paths += [str(OUT/x) for x in ['statistic.py','precheck.py','worker.cjs','run.py']]
    paths += [str(HB/x) for x in ['factory_step119.cjs','replay_step119.py','study_step119.py']]
    jobs={
      'calibration':cohort('calibration','uniform','A',149000000,85,43)+
                    cohort('calibration','uniform','BE3',149001000,85,42)+
                    cohort('calibration','uniform','E',149002000,86,43),
      'pilot':cohort('pilot','TC','BE3',149010000,32)+cohort('pilot','uniform','BE3',149020000,32),
      'family':cohort('family','TC','BE3',149100000,128)+
               cohort('family','uniform','BE3',149110000,128)+
               cohort('family','Hb','BE3',149120000,128)+
               cohort('family','O3','BE3',149130000,128)+
               cohort('family','uniform','E',149140000,128)}
    trials=[x['trial'] for v in jobs.values() for x in v]
    assert len(set(trials))==len(trials)
    for stage,js in jobs.items():save('generated/'+stage+'_jobs.json',js)
    z=dict(step=149,start_utc=START.isoformat(),frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
           cap_seconds=10800,research_cutoff_seconds=9600,namespace=149000000,
           owned=['results/favoured_set_eye_test_20261029/','notes/FAVOURED_SET_EYE_TEST_20261029.md',
                  'notes/pending/step149_IDEAS_ROWS.md'],
           statistic=dict(mask=MASK,folds=GROUPS,lengths=LENGTHS,unit='one nine-body packet',
                          tie_rule=TIE_RULE,denominator=876,flag='T > sealed tau'),
           stage0='first8 step127 validation packets per arm; exact unchanged calc replay, then fractional ties',
           stage1=dict(required=read('PRECHECK.json')['flag_flips']>0,n=256,
                       source_counts=dict(A=85,BE3=85,E=86),
                       rounding='256 cannot split exactly3ways; extra packet assigned to maximum agreement armE',
                       threshold='ascending one-based ceil(.95*256)=244; strict greater-than; no interpolation'),
           stage2=dict(n_per_arm=32,TC_min=12,uniform_max=4,
                       fisher='one-sided greater: [[TC_flag,TC_no],[uniform_flag,uniform_no]]',p_max_strict=.01),
           stage3=dict(n_per_family=128,interval='two-sided equal-tail exact Clopper-Pearson95',
                       preference=['TC_BE3','Hb_BE3','O3_BE3'],
                       nonpreference_pool=['uniform_BE3','uniform_E'],
                       O3_reason='O3 explicitly has41 favoured labels in a keyed41site region; not a non-preference control',
                       likelihood_ratio='empirical outcome frequency per family / pooled outcome frequency in two uniform cohorts; zero denominator -> infinity unless numerator also0 (undefined)',
                       rank='counts less/equal/greater plus midrank fraction; descriptive, no additional hypothesis test',
                       completion_pass='all640 packets legal, scored and sealed; no extra outcome gate'),
           source=dict(default='unchanged Q.source(trial,A) from steps109/121',
                       BE3='same baseline; forks in ascending order2,5,9,20,24; uniform child and inclusive same-book fragment start; overwrite3letters after fork, descendant overwrites; whole-plan opening-tree rejection only',
                       E='unchanged Q.source(trial,E): substitution0, only required forks differ',
                       caveat='source mix brackets repetition using named arms; no Eye-based empirical matching or tuning'),
           keys=dict(TC='step109 m16 level3 c=.015673386',uniform='unchanged K.makeKey(16)',
                     Hb='step119/105 m20 strength1.6, causal state-dependent biased drift',
                     O3='step124 O3 cross_mean=.854198803'),
           jobs={k:pin(G/(k+'_jobs.json')) for k in jobs},pins=[pin(p) for p in sorted(set(paths))],
           eye=dict(prior='published all-nine geometry/opening tree, repetition, b/C6 and historical calibration/power reports already known; not independent heldout discovery',
                    unexamined='new fractional-tie heldout T and its frozen family reading',
                    path='data/derived/messages.json',names=['E1','W1','E2','W2','W3','E3','E4','W4','E5'],
                    mapping='one packet, in names order; each messages[name].values.slice(1) is the published c1 body; discard first header value only',
                    authorized_only='Stage0/1/2/3 pass, PREREG.json with numeric LR table sealed; exactly one call, no decryption'),
           resource='one active worker; numerical/runtime pools1; repository-local caches; no subagents')
    save('PROTOCOL.json',z);save('PROTOCOL_SEAL.json',pin(OUT/'PROTOCOL.json'))
    checkpoint('protocol_after')
def verify():
    p=read('PROTOCOL.json')
    assert pin(OUT/'PROTOCOL.json')['sha256']==read('PROTOCOL_SEAL.json')['sha256']
    for x in p['pins']:
        assert pin(x['path'])==x,x['path']
    for x in p['jobs'].values():assert pin(x['path'])==x
    return p
def generate(stage):
    verify();dst=G/(stage+'_packets.jsonl')
    worker('batch',G/(stage+'_jobs.json'),dst)
    return dst
def estimates(stage,path):
    es=[]
    with (G/(stage+'_scores.jsonl')).open('x') as f:
        for x in rows(path):
            z={k:x[k] for k in ['stage','family','source','trial','language','book']}
            z.update(score(x['S']));f.write(json.dumps(z,separators=(',',':'))+'\n');es.append(z)
    save(stage.upper()+'_SEAL.json',dict(packets=pin(path),scores=pin(G/(stage+'_scores.jsonl')),
          utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    return es
def calibration():
    checkpoint('stage1_before');p=verify()
    if p['stage1']['required']:
        es=estimates('calibration',generate('calibration'));vals=sorted(x['T'] for x in es)
        tau=vals[243]
        z=dict(n=256,tau=tau,order_one_based=244,strict=True,
               training_flags=sum(v>tau for v in vals),source_counts=p['stage1']['source_counts'],
               min=vals[0],median=(vals[127]+vals[128])/2,max=vals[-1],
               utc=dt.datetime.now(dt.timezone.utc).isoformat())
    else:z=dict(tau=TAU,strict=True,retained_from_step127=True)
    save('THRESHOLD.json',z);save('THRESHOLD_SEAL.json',pin(OUT/'THRESHOLD.json'))
    checkpoint('stage1_after');print(json.dumps(z))
def threshold():
    assert pin(OUT/'THRESHOLD.json')==read('THRESHOLD_SEAL.json')
    return read('THRESHOLD.json')['tau']
def pilot():
    from scipy.stats import fisher_exact
    checkpoint('stage2_before');tau=threshold()
    es=estimates('pilot',generate('pilot'))
    counts={f:sum(x['T']>tau for x in es if x['family']==f) for f in ['TC','uniform']}
    p=float(fisher_exact([[counts['TC'],32-counts['TC']],[counts['uniform'],32-counts['uniform']]],alternative='greater').pvalue)
    ok=counts['TC']>=12 and counts['uniform']<=4 and p<.01
    z=dict(passed=ok,n_per_arm=32,flags=counts,fisher_one_sided_p=p,tau=tau,
           reading='PASS' if ok else 'TOO WEAK UNDER THE LEAD SOURCE')
    save('PILOT.json',z);checkpoint('stage2_after_'+z['reading']);print(json.dumps(z))
def cp(k,n):
    from scipy.stats import beta
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,
            float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def family():
    checkpoint('stage3_before');assert read('PILOT.json')['passed'];verify()
    path=generate('family');raw=rows(path)
    spec=importlib.util.spec_from_file_location('step119',HB/'replay_step119.py')
    hb=importlib.util.module_from_spec(spec);spec.loader.exec_module(hb)
    # Step119 unchanged physical transition/decoder, applied to fresh BE3 source.
    converted=G/'family_complete_packets.jsonl'
    with converted.open('x') as f:
        for i,x in enumerate(raw):
            if x['family']=='Hb':
                x['S']=[hb.transform(x['key'],row,1.6) for row in x['pt']]
                assert [hb.transform(x['key'],row,1.6,True) for row in x['S']]==x['pt']
                assert [len(b) for b in x['S']]==LENGTHS
                assert [hb.lcp(a,b) for j,a in enumerate(x['S']) for b in x['S'][j+1:]]==[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
                assert all(a!=b for row in x['S'] for a,b in zip(row,row[1:]))
                x.update(roundtrip_characters=1027,doubles=0)
                if i%16==0:checkpoint('stage3_Hb_progress_'+str(i))
            f.write(json.dumps(x,separators=(',',':'))+'\n')
    es=estimates('family',converted);tau=threshold();summaries={}
    for x in es:x['cohort']=x['family']+'_'+x['source']
    for name in sorted({x['cohort'] for x in es}):
        selected=[x for x in es if x['cohort']==name];n=len(selected);assert n==128
        k=sum(x['T']>tau for x in selected)
        summaries[name]=dict(k=k,n=n,rate=k/n,cp95=cp(k,n))
    pooled_k=sum(summaries[n]['k'] for n in ['uniform_BE3','uniform_E']);pooled_n=256
    def ratio(a,b):return a/b if b else ('infinity' if a else 'undefined')
    table={name:dict(FLAG=ratio(s['rate'],pooled_k/pooled_n),
                    NO_FLAG=ratio(1-s['rate'],1-pooled_k/pooled_n)) for name,s in summaries.items()}
    z=dict(passed=True,families=summaries,nonpreference_pool=dict(k=pooled_k,n=pooled_n,cp95=cp(pooled_k,pooled_n)),
           likelihood_ratios=table)
    save('FAMILY.json',z)
    prereg=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),protocol=pin(OUT/'PROTOCOL.json'),
                threshold=read('THRESHOLD.json'),family=pin(OUT/'FAMILY.json'),
                likelihood_ratios=table,nonpreference_pool=z['nonpreference_pool'],
                eye=read('PROTOCOL.json')['eye'],mask=MASK,folds=GROUPS,
                interpretation='descriptive empirical discrimination conditional on fixed families/source priors; no key bits, physical sites or plaintext; no posterior odds',
                stage0_pass=read('PRECHECK.json')['passed'],stage2_pass=read('PILOT.json')['passed'],stage3_pass=True)
    save('PREREG.json',prereg);save('PREREG_SEAL.json',pin(OUT/'PREREG.json'))
    checkpoint('stage3_after');print(json.dumps(z))
def eye():
    checkpoint('stage4_before');verify();threshold()
    assert pin(OUT/'PREREG.json')==read('PREREG_SEAL.json')
    p=read('PREREG.json');assert p['stage0_pass'] and p['stage2_pass'] and p['stage3_pass']
    # Atomic attempt marker prevents even an unsuccessful second access.
    save('EYE_ATTEMPT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),prereg=pin(OUT/'PREREG.json')))
    raw=json.loads((ROOT/p['eye']['path']).read_text())
    bodies=[raw['messages'][name]['values'][1:] for name in p['eye']['names']]
    result=score(bodies);tau=p['threshold']['tau'];flag=result['T']>tau
    ranks={}
    for name in read('FAMILY.json')['families']:
        f,s=name.split('_');values=[x['T'] for x in rows(G/'family_scores.jsonl') if x['family']==f and x['source']==s]
        lt=sum(v<result['T'] for v in values);eq=sum(v==result['T'] for v in values)
        ranks[name]=dict(n=len(values),less=lt,equal=eq,greater=len(values)-lt-eq,midrank_fraction=(lt+eq/2)/len(values))
    outcome='FLAG' if flag else 'NO_FLAG'
    z=dict(T=result['T'],heldout_hits=result['heldout_hits'],tau=tau,result=outcome,
           ranks=ranks,likelihood_ratios={n:r[outcome] for n,r in p['likelihood_ratios'].items()},
           eye_packet_reads=1,statistic_calls=1,readable_text=False,
           declaration='No decryption, key/site/letter inference or fitted model; no descriptive set was used for inference.')
    save('EYE.json',z);checkpoint('stage4_after');print(json.dumps(z))
def manifest():
    save('GENERATED_MANIFEST.json',dict(files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]))
    checkpoint('manifest_after')
if __name__=='__main__':
    dict(freeze=freeze,calibration=calibration,pilot=pilot,family=family,eye=eye,manifest=manifest)[sys.argv[1]]()
