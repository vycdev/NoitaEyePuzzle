#!/Users/vycdev/eyeloop/venv/bin/python
"""Post-seal correction: inherited threshold-sign family and producer aggregate checks.
The pre-seal paired inference is preserved, not relabelled as the inherited test.
"""
import json, math, pathlib, statistics
import numpy as np
from scipy.stats import binom
R=pathlib.Path(__file__).resolve().parent; G=R/'generated'
P=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane7/results/key_source_calibrated_window_fresh_run_20261030')
A=['OR4_SUF_0.375','OR3_SUF_0.875','OR2_FULL_0.3125']
result=json.loads((G/'sealed_result.json').read_text()); diffs=[];checks=0

def check(name,a,b):
    global checks
    checks+=1
    if isinstance(a,(float,int)) and isinstance(b,(float,int)): ok=abs(a-b)<=1e-9
    elif isinstance(a,list) and isinstance(b,list): ok=len(a)==len(b) and all(abs(x-y)<=1e-9 for x,y in zip(a,b))
    else:ok=a==b
    if not ok:diffs.append({'field':name,'own':a,'producer':b})

def threshold_tests(rows):
    tests={}
    for arm in A:
        values=[r['E8'] for r in rows if r['id']==arm and r['E8'] is not None]
        above=sum(x>.227 for x in values);below=sum(x<.227 for x in values);n=above+below
        for label,k in [('above',above),('below',below)]:tests[arm+':'+label]={'raw_p':float(binom.sf(k-1,n,.5))}
    rank=sorted(tests,key=lambda k:tests[k]['raw_p']);running=0
    for i,k in enumerate(rank):
        running=max(running,min(1,tests[k]['raw_p']*(len(rank)-i))); tests[k]['holm_p']=running
    return tests

for stage in ('pilot','main'):
    rows=json.loads((G/(stage+'_full_sealed_rows.json')).read_text()); producer=json.loads((P/(stage.upper()+'.json')).read_text());own=result[stage]
    for arm,x in own.items():
        y=producer['cells'][arm]
        for field,other in [('n','n'),('joint','joint'),('corner','corner')]:check(stage+'/'+arm+'/'+field,x[field],y[other])
        check(stage+'/'+arm+'/jointCI',x['joint_CI'],y['joint95_CP'])
        check(stage+'/'+arm+'/floors',x['floor_hits'],y['floors'])
        for f in ('S2','E8'):check(stage+'/'+arm+'/'+f,x[f],y[f]['median'])
        e=[sum(r['events'][i] for r in rows if r['id']==arm) for i in range(64)];q=[sum(r['risk'][i] for r in rows if r['id']==arm) for i in range(64)]
        check(stage+'/'+arm+'/events',e,y['first_return']['events']);check(stage+'/'+arm+'/risk',q,y['first_return']['risk']);check(stage+'/'+arm+'/H',x['H'],y['first_return']['H'])
    tt=threshold_tests(rows)
    for k in tt:
        for f in ('raw_p','holm_p'):check(stage+'/'+k+'/'+f,tt[k][f],producer['holm_E8_tests'][k][f])
    if stage=='main':
        check('main/verdict',result['decision']['verdict'],producer['verdict']);check('main/best',result['decision']['best'],producer['best']);check('main/escape',result['decision']['escape'],producer['escaping'])
    else:check('pilot/verdict','PILOT_PASS' if result['pilot_control'] else 'FAILED_CONTROL',producer['verdict'])
    result[stage+'_threshold_sign_postseal']=tt
rows=json.loads((G/'pilot_full_sealed_rows.json').read_text());nat={r['trial']:r for r in rows if r['id']=='NAT'};plant={r['trial']:r for r in rows if r['id']=='PLANT_FULL'}
assert nat.keys()==plant.keys();d={k:plant[k]['E8']-nat[k]['E8'] for k in nat}; shifts=list(d.values()); physical={'median_shift':statistics.median(shifts),'mean_shift':statistics.mean(shifts)}
power=json.loads((P/'POWER.json').read_text())
for f in physical:check('pilot/power/'+f,physical[f],power['physical'][f])
rng=np.random.default_rng(503000002);groups=[[d[k] for k in nat if nat[k]['language']==lang] for lang in ('en','fi')];draw=[]
for _ in range(4000):draw.append(statistics.mean([g[int(i)] for g in groups for i in rng.integers(0,len(g),len(g))]))
physical['independent_mean_shift_CI']=[float(x) for x in np.quantile(draw,[.025,.975])]
result['pilot_shift_postseal']=physical
out={'comparison_fields':checks,'differences':diffs,'threshold_sign':{stage:result[stage+'_threshold_sign_postseal'] for stage in ('pilot','main')},'pilot_shift':physical,'producer_power_receipt_shared':{'outer_rejections':power['outer_rejections'],'outer_total':power['outer_total'],'checks':power['checks']},'limitation':'post-seal correction; frozen inference compared paired arms instead of fixed-threshold directions; preparation did not detect this'}
(R/'POSTSEAL_COMPARISON.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
print('fields',checks,'differences',len(diffs));print(diffs[:10]);print(physical)
