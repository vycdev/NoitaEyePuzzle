"""The same serialized finalizer is rehearsed before pilot and main."""
from common import *
from collections import Counter
import math
import numpy as np
import score327

def close(stage):
    clock(stage+' before output seal')
    paths=[GEN/(stage+'.jsonl'),OUT/(stage.upper()+'_WORKER.json')]
    p=OUT/(stage.upper()+'_CLOSED_SEAL.json')
    if p.exists():raise RuntimeError('refuse to overwrite historical seal')
    save(p.name,{'stage':stage,'utc':dt.datetime.now(dt.timezone.utc).isoformat(),'files':[pin(p) for p in paths],'code_seal':pin(OUT/'FREEZE.json')})
    clock(stage+' closed-output checkpoint')

def verify(stage):
    z=read(stage.upper()+'_CLOSED_SEAL.json')
    for q in z['files']:assert pin(ROOT/q['path'])==q
    assert z['code_seal']==pin(OUT/'FREEZE.json')
    for q in read('FREEZE.json')['files']:assert pin(ROOT/q['path'])==q, q['path']

def s2_score(bursts,spectra):
    logs={r:sum(math.log(spectra[r]['probabilities'][min(b,120)-1]) for b in bursts) for r in CANDIDATES}
    return {'log_composite_likelihood':logs,'best':sorted(logs,key=lambda r:(-logs[r],r))[0]}

def independent_bursts(S):
    out=[]
    for p in score327.PAIRS:
        x,y,o=S[p['i']],S[p['j']],p['opening']
        m=[a==b for a,b in zip(x,y)]
        assert all(m[:o]) and not m[o]
        last=max([o-1]+[t for t in range(o,len(m)) if m[t]])
        start=None
        for t in range(o,last+1):
            if not m[t] and start is None:start=t
            if m[t] and start is not None:
                if m[start-1]:out.append(t-start)
                start=None
    return out

def histograms(rows,folds):
    result={}
    for f in folds:
        q={r:Counter() for r in CANDIDATES}
        for z in rows:
            if z['null'] or z['fold']==f or z['truth'] not in CANDIDATES:continue
            q[z['truth']].update(z['bursts'])
        assert all(q[r] for r in CANDIDATES)
        result[f]={r:{'counts':[q[r][j] for j in range(1,121)],'alpha':.5,
                       'probabilities':[(q[r][j]+.5)/(sum(q[r].values())+60) for j in range(1,121)]} for r in CANDIDATES}
    return result

def auc(pos,neg):
    return sum((a>b)+.5*(a==b) for a in pos for b in neg)/(len(pos)*len(neg))

def ratio(q,a,b,score):
    z=q[score]['log_composite_likelihood'];return z[a]-z[b]

def distribution(v,eye):
    v=np.asarray(v,dtype=float);n=len(v)
    ps=[0,.005,.025,.25,.5,.75,.975,.99,.995,1]
    quant={str(p):float(np.quantile(v,p,method='linear')) for p in ps}
    return {'n':n,'mean':float(np.mean(v)),'sd':float(np.std(v,ddof=1)) if n>1 else 0.,'quantiles':quant,
            'eye_log_ratio':eye,'eye_percentile_midrank':100.*(sum(v<eye)+.5*sum(v==eye))/n,
            'eye_empirical_cdf_percent':100.*sum(v<=eye)/n,'at_or_above_eye':int(sum(v>=eye)),
            'at_or_above_eye_rate':float(np.mean(v>=eye))}

def chance(v,threshold):
    from scipy.stats import beta
    k=sum(x>=math.log(threshold) for x in v);n=len(v)
    return {'ratio_threshold':threshold,'hits':k,'n':n,'rate':k/n,
            'exact95_reference':[0. if k==0 else float(beta.ppf(.025,k,n-k+1)),1. if k==n else float(beta.ppf(.975,k+1,n-k))]}

def summarize(rows,models,eye):
    out={};eye_scores={'S1':score327.likelihood(eye['burst_lengths'],read_reference_spectra())}
    e2=[s2_score(eye['burst_lengths'],models[f]) for f in sorted(models)]
    elog={r:sum(z['log_composite_likelihood'][r] for z in e2)/len(e2) for r in CANDIDATES}
    eye_scores['S2']={'log_composite_likelihood':elog,'best':sorted(elog,key=lambda r:(-elog[r],r))[0],
                       'fold_log_composite_likelihoods':[z['log_composite_likelihood'] for z in e2]}
    for score in ('S1','S2'):
        conf={r:{c:0 for c in CANDIDATES} for r in READERS};nconf={r:{c:0 for c in CANDIDATES} for r in READERS}
        for z in rows:(nconf if z['null'] else conf)[z['truth']][z[score]['best']]+=1
        ds={}
        for a,b in RATIOS:
            e=eye_scores[score]['log_composite_likelihood'][a]-eye_scores[score]['log_composite_likelihood'][b]
            ds[a+'/'+b]={}
            for r in READERS:
                for null in (False,True):
                    vals=[ratio(z,a,b,score) for z in rows if z['truth']==r and z['null']==null]
                    ds[a+'/'+b][r+('_NULL' if null else '')]=distribution(vals,e)
        chances={}
        for r in READERS:
            for null in (False,True):
                vals=[ratio(z,'LF4','LF3',score) for z in rows if z['truth']==r and z['null']==null]
                chances[r+('_NULL' if null else '')]={'literal_2.3e7':chance(vals,2.3e7),'exact327_ratio':chance(vals,eye['aggregate']['likelihood_ratios']['LF4']['LF3'])}
        out[score]={'confusion_rows':READERS,'confusion_columns':CANDIDATES,'confusion':conf,'null_confusion':nconf,
                    'pairwise_distributions':ds,'chance_LF4_over_LF3':chances,'eye':eye_scores[score]}
    return out

def read_reference_spectra():
    return json.loads((ROOT/'results/reader_window_bursts_20261029/MAIN.json').read_text())['eye_spectrum']

def verdict(summary):
    # A candidate X must pass against every other scored Y, and its X/Y
    # contrast must also reject the fourth truth reader TB3 in the right tail.
    details={};passing=[]
    for x in CANDIDATES:
        checks=[]
        for y in CANDIDATES:
            if x==y:continue
            for score in ('S1','S2'):
                ds=summary[score]['pairwise_distributions'];key=x+'/'+y;sign=1
                if key not in ds:key=y+'/'+x;sign=-1
                for truth in READERS:
                    d=ds[key][truth];e=sign*d['eye_log_ratio'];q=d['quantiles']
                    low=q['0.025'] if sign==1 else -q['0.975'];hi=q['0.975'] if sign==1 else -q['0.025']
                    if truth==x:passed=low<=e<=hi
                    else:
                        limit=q['0.99'] if sign==1 else d['negative_q99']
                        passed=e>limit
                    checks.append({'X':x,'Y':y,'score':score,'truth':truth,'passed':bool(passed)})
        details[x]=checks
        if all(z['passed'] for z in checks):passing.append(x)
    fits={}
    for truth in READERS:
        coords=[]
        for key,d in summary['S2']['pairwise_distributions'].items():
            z=d[truth];q=z['quantiles'];coords.append(q['0.005']<=z['eye_log_ratio']<=q['0.995'])
        fits[truth]=all(coords)
    result='CALIBRATED_'+passing[0] if len(passing)==1 else 'ALL_MISFIT' if not any(fits.values()) else 'AMBIGUOUS'
    return {'verdict':result,'candidate_checks':details,'S2_coordinatewise_central99_fits':fits,
            'scope':'Three pairwise-log-ratio marginal central99 intervals form a rectangular diagnostic, not a simultaneous99% region or a universal model exclusion.'}

def finalize(stage):
    clock(stage+' before sealed finalizer');verify(stage)
    rows=[];spectra=read_reference_spectra()
    for line in (GEN/(stage+'.jsonl')).read_text().splitlines():
        q=json.loads(line);z=score327.counts(q['S'],spectra);assert z['burst_lengths']==independent_bursts(q['S'])
        assert all(1<=b<=120 for b in z['burst_lengths'])
        rows.append({k:q[k] for k in ('trial','index','fold','truth','null','language')} | {'bursts':z['burst_lengths'],'S1':z['aggregate']})
    folds=sorted({q['fold'] for q in rows});models=histograms(rows,folds)
    for q in rows:q['S2']=s2_score(q['bursts'],models[q['fold']])
    power={}
    for score in ('S1','S2'):
        pos=[ratio(q,'LF4','LF3',score) for q in rows if q['truth']=='LF4' and not q['null']]
        neg=[ratio(q,'LF4','LF3',score) for q in rows if q['truth']=='LF3' and not q['null']]
        power[score]={'auc_LF4_vs_LF3':auc(pos,neg),'n_LF4':len(pos),'n_LF3':len(neg)}
    result={'stage':stage,'rows':len(rows),'power':power,'power_pass':any(z['auc_LF4_vs_LF3']>=.75 for z in power.values()),
            'S2_folds':folds,'S2_training_group_counts':{str(f):{r:sum(q['truth']==r and not q['null'] and q['fold']!=f for q in rows) for r in CANDIDATES} for f in folds},
            'total_bursts':{r+('_NULL' if null else ''):sum(len(q['bursts']) for q in rows if q['truth']==r and q['null']==null) for r in READERS for null in (False,True)}}
    if stage in ('rehearsal','main'):
        eye=json.loads((ROOT/'results/reader_window_bursts_20261029/EYE.json').read_text())
        result['summary']=summarize(rows,models,eye)
        for score in ('S1','S2'):
            for (a,b),d in zip(RATIOS,result['summary'][score]['pairwise_distributions'].values()):
                for r in READERS:
                    for null in (False,True):
                        vals=[-ratio(q,a,b,score) for q in rows if q['truth']==r and q['null']==null]
                        d[r+('_NULL' if null else '')]['negative_q99']=float(np.quantile(vals,.99,method='linear'))
        result['decision']=verdict(result['summary'])
    scored=GEN/(stage+'_scores.jsonl');scored.write_text(''.join(json.dumps(q,sort_keys=True)+'\n' for q in rows))
    (GEN/(stage+'_S2_spectra.json')).write_text(json.dumps(models,sort_keys=True)+'\n')
    save(stage.upper()+'.json',result);clock(stage+' finalizer checkpoint')
    print(json.dumps({'stage':stage,'power':power,'pass':result['power_pass'],'rows':len(rows)}),flush=True)
    return result

def rehearse():
    clock('1 before full serialized rehearsal');z=finalize('rehearsal')
    a=pin(OUT/'REHEARSAL.json');b=pin(GEN/'rehearsal_scores.jsonl');c=pin(GEN/'rehearsal_S2_spectra.json')
    z2=finalize('rehearsal');assert z==z2 and a==pin(OUT/'REHEARSAL.json') and b==pin(GEN/'rehearsal_scores.jsonl') and c==pin(GEN/'rehearsal_S2_spectra.json')
    eye=json.loads((ROOT/'results/reader_window_bursts_20261029/EYE.json').read_text())
    scored=score327.likelihood(eye['burst_lengths'],read_reference_spectra());assert scored==eye['aggregate']
    assert [v for p in eye['pairs'] for v in p['burst_lengths']]==eye['burst_lengths']
    # Exercise both truncation boundaries and the frozen burst extractor.
    masks=['='*24+'!'*4+'='*4+'!'*4+'='*13+'!'*9,'='*24+'!'*7,'='*24+'!'*4+'=']
    expected=[[4,4],[],[4]]
    for mask,want in zip(masks,expected):
        a=list(range(len(mask)));b=[v if mask[t]=='=' else v+1000 for t,v in enumerate(a)]
        p=[{'i':0,'j':1,'opening':24,'pair':'synthetic'}];assert score327.counts([a,b],read_reference_spectra(),p)['burst_lengths']==want
    # Mutation must reach the actual finalizer, rather than just a toy counter.
    q=json.loads((GEN/'rehearsal.jsonl').read_text().splitlines()[0]);orig=score327.counts(q['S'],read_reference_spectra())
    mutated=json.loads(json.dumps(q['S']));p=score327.PAIRS[0];o=p['opening'];mutated[p['j']][o]=mutated[p['i']][o]
    caught=False
    try:score327.counts(mutated,read_reference_spectra())
    except AssertionError:caught=True
    assert caught
    save('REHEARSAL_CHECKS.json',{'status':'PASS','full_serialized_repeated_finalizer_identical':True,'two_groups_per_reader':True,
          'S1_exact_equal_to327_aggregate':scored,'total_published_eye_bursts':len(eye['burst_lengths']),
          'truncation_fixture_bursts':expected,'real_finalizer_mutation_detected':caught,'code_seal':pin(OUT/'FREEZE.json')})
    clock('1 rehearsal checkpoint')

if __name__=='__main__':
    if sys.argv[1]=='close':close(sys.argv[2])
    elif sys.argv[1]=='rehearse':rehearse()
    else:finalize(sys.argv[1])
