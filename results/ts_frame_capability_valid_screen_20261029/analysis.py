"""Complete saved/fresh inference, paired uncertainty and independently checked metrics.

No generator or target input is imported. Production card/detector dependencies remain shared.
"""
import os,sys,json,math,statistics,random
from pathlib import Path
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[name]='1'
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts')
import marathon8b_card_20261029 as C
import onset,shape,counter155,scatter,independent as V
import numpy as np
C.OUT=HERE;C.GEN=HERE/'generated'
H=(2,3,4,6);ARMS=(2,3,6);BINS=((0,4),(4,8),(8,16),(16,32),(32,64))
MARGINAL_NAMES=('F_early_count','F_late_count','midpoint_log_rate_slope','R_early_over_R_flat')
MARGINAL_VALUES=counter155.stats([4,11,17,34,17],[144,144,288,576,1152])

def equal(a,b,path=''):
    if isinstance(a,bool) or isinstance(b,bool):assert type(a)==type(b) and a==b,(path,a,b)
    elif isinstance(a,int) and isinstance(b,int):assert a==b,(path,a,b)
    elif isinstance(a,(int,float)) and isinstance(b,(int,float)):
        assert a==b or abs(a-b)<=1e-9,(path,a,b)
    elif isinstance(a,dict):
        assert isinstance(b,dict) and a.keys()==b.keys(),(path,list(a),list(b))
        for k in a:equal(a[k],b[k],path+'/'+str(k))
    elif isinstance(a,list):
        assert isinstance(b,list) and len(a)==len(b),(path,len(a),len(b))
        for i,(x,y) in enumerate(zip(a,b)):equal(x,y,path+'/'+str(i))
    else:assert a==b,(path,a,b)

def safe(x):
    if isinstance(x,float) and not math.isfinite(x):return '+Infinity' if x>0 else '-Infinity' if x<0 else 'NaN'
    if isinstance(x,dict):return {k:safe(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [safe(v) for v in x]
    if isinstance(x,np.generic):return safe(x.item())
    return x

def score(q):
    s=C.score(q)[0];o=onset.recount(q['S']);sh=shape.from_lags(o['lag_counts'],o['opportunities'])
    for k in ['id','trial','control','stage','book','language','h']:
        if k in q:s[k]=q[k]
    for k in ['S2','E8','P8','median_onset','pairs_with_returns','lag_counts','opportunities','bins']:s[k]=o[k]
    for k in ['shape','R_early','R_flat']:s[k]=sh[k]
    s.update(C6=q['values']['C6'],guards=sum(x['guards'] for x in q['trace']))
    s['guard_by_body']=[x['guards'] for x in q['trace']]
    s['v5_marginals']=dict(zip(MARGINAL_NAMES,counter155.stats(o['bins'],[sum(o['opportunities'][a:b]) for a,b in BINS])))
    s['roundtrip_characters']=sum(map(len,q['pt']))
    s['rejections']=q.get('rejections');s['structural_attempts']=q.get('structural_attempts')
    return s

def flags(s):
    corner=s['b']>=110.904 and s['S2']<=66
    triple=corner and s['C6']>=32.5091324
    onset_hit=triple and s['E8'] is not None and s['E8']<=.227
    onset_exact=triple and s['E8'] is not None and s['E8']<=15/66
    sh=s['S2']>0 and s['shape']<=shape.REGION
    return dict(corner=corner,triple=triple,onset=onset_hit,onset_exact=onset_exact,shape=sh,onset_shape=onset_hit and sh,onset_shape_exact=onset_exact and sh,packet_structure_joint=s['joint'] is True)

def interval(values):
    v=sorted(x for x in values if x is not None);n=len(v)
    if not n:return dict(n=0,missing=len(values),central95=None,median=None,ranks=None)
    lo,hi=math.ceil(.025*n),math.ceil(.975*n)
    return dict(n=n,missing=len(values)-n,central95=[v[lo-1],v[hi-1]],median=statistics.median(v),ranks=[lo,hi])

def contains(dist,value):return dist['central95'] is not None and dist['central95'][0]<=value<=dist['central95'][1]

def legacy_slope(rows):
    c=[sum(q['lag_counts'][i] for q in rows) for i in range(32)];o=[sum(q['opportunities'][i] for q in rows) for i in range(32)]
    v=[(i+1,math.log(a/b),b) for i,(a,b) in enumerate(zip(c,o)) if a and b]
    if len(v)<2:return None
    sw=sum(z for _,_,z in v);mx=sum(x*z for x,_,z in v)/sw;my=sum(y*z for _,y,z in v)/sw
    return sum(z*(x-mx)*(y-my) for x,y,z in v)/sum(z*(x-mx)**2 for x,_,z in v)

def cell(rows):
    if not rows:return {'status':'NOT_RUN','n':0}
    card=C.summarize(rows);tot=[sum(s['bins'][i] for s in rows) for i in range(5)];op=[sum(sum(s['opportunities'][a:b]) for s in rows) for a,b in BINS]
    metrics={k:interval([s[k] for s in rows]) for k in ['S2','E8','shape','C6','guards','P8','median_onset','pairs_with_returns']}
    margin={k:dict(interval([s['v5_marginals'][k] for s in rows]),published=v) for k,v in zip(MARGINAL_NAMES,MARGINAL_VALUES)}
    for k,v in zip(MARGINAL_NAMES,MARGINAL_VALUES):margin[k]['contains']=contains(margin[k],v)
    counts={k:sum(flags(s)[k] for s in rows) for k in flags(rows[0])}
    joint=card['pass'] and contains(metrics['S2'],66)
    candidate=joint and contains(metrics['E8'],15/66) and counts['onset_shape']>=2
    # This v5 is explicitly a provisional COHORT intersection. No packet box.
    v5=joint and all(d['contains'] for d in margin.values())
    flips=[dict(trial=s['trial'],h=s.get('h'),control=s.get('control'),E8=s['E8']) for s in rows if flags(s)['onset']!=flags(s)['onset_exact']]
    sortedguards=sorted(s['guards'] for s in rows)
    return dict(status='SAVED_REHEARSAL' if rows[0].get('rehearsal') else 'RUN',n=len(rows),card=card,metrics=metrics,counts=counts,joint=joint,candidate=candidate,provisional_v5_cohort=v5,v5_marginals=margin,bins=tot,opportunities=op,rates=[c/o if o else None for c,o in zip(tot,op)],guards=dict(total=sum(sortedguards),zero_packets=sum(x==0 for x in sortedguards),minimum=sortedguards[0],maximum=sortedguards[-1],distribution=interval(sortedguards),body_totals=[sum(s['guard_by_body'][i] for s in rows) for i in range(9)]),flip_identities=flips,legacy159=dict(F_early=sum(tot[:2])/sum(tot[:4]) if sum(tot[:4]) else None,F_late=tot[3]/sum(tot[:4]) if sum(tot[:4]) else None,early_plateau=(tot[0]/op[0])/(sum(tot[1:4])/sum(op[1:4])) if sum(tot[1:4]) else None,log_rate_slope=legacy_slope(rows)),rejections=dict(opening_tree=sum(s.get('rejections',{}).get('opening_tree',0) for s in rows),doubles=sum(s.get('rejections',{}).get('doubles',0) for s in rows)))

def tables(rows,arms):
    out={}
    for h in arms:
        out[str(h)]={}
        for control in [False,True]:
            rs=[s for s in rows if s['h']==h and s['control']==control]
            out[str(h)][str(control).lower()]={'all':cell(rs),'language':{lang:cell([s for s in rs if s['language']==lang]) for lang in ['en','fi']},'book':{str(book):cell([s for s in rs if s['book']['id']==book]) for book in sorted({s['book']['id'] for s in rs})}}
    return out

def fixed_signs():
    r=random.Random(205000001)
    return np.asarray([[r.choice([-1,1]) for _ in range(32)] for _ in range(9999)],dtype=np.int16)

def holm(p):
    order=sorted(range(len(p)),key=lambda i:p[i]);out=[None]*len(p);run=0.
    for rank,i in enumerate(order):run=max(run,min(1.,(len(p)-rank)*p[i]));out[i]=run
    return out

def sign_test(d,signs):
    a=np.asarray(d,dtype=float);obs=abs(float(a.sum()));null=np.abs(signs@a)
    return (1+int(np.count_nonzero(null>=obs)))/10000

def pilot(rows,trials,signs):
    idx={(s['trial'],s['h'],s['control']):s for s in rows};tests={}
    for h in ARMS:
        d=[idx[t,h,False]['S2']-idx[t,4,False]['S2'] for t in trials]
        rs=[idx[t,h,False] for t in trials];ca=C.summarize(rs)
        tests[str(h)]=dict(differences=d,mean=statistics.mean(d),raw_p=sign_test(d,signs),structure_hits={k:sum(s['hits'][k] is True for s in rs) for k in C.THRESHOLDS},mechanics_pass=all(s['roundtrip_characters']==1027 for s in rs),zero_doubles=ca['doubles']==0)
    for h,p in zip(ARMS,holm([tests[str(h)]['raw_p'] for h in ARMS])):
        t=tests[str(h)];t['holm_p']=p;t['structure_pass']=all(v>=4 for v in t['structure_hits'].values());t['advance']=abs(t['mean'])>=3 and p<.01 and t['structure_pass'] and t['mechanics_pass'] and t['zero_doubles']
    advancing=[h for h in ARMS if tests[str(h)]['advance']]
    return dict(status='PASS' if advancing else 'PILOT STOP',tests=tests,advancing=advancing)

def bootstrap(rows,arms,trials,resamples=9999):
    """Whole paired trial cluster; same draws for every H/control, EN/FI-stratified."""
    idx={(s['trial'],s['h'],s['control']):s for s in rows};languages=[idx[t,4,False]['language'] for t in trials]
    rng=np.random.default_rng(205000002)
    groups=[np.asarray([i for i,v in enumerate(languages) if v==language]) for language in ['en','fi']]
    take=np.concatenate([rng.choice(g,size=(resamples,len(g)),replace=True) for g in groups if len(g)],axis=1)
    # This single matrix is reused for all columns, including shared controls.
    columns=['S2','b','C6','E8','guards']+list(flags(rows[0]))+['structure_'+k for k in C.THRESHOLDS]
    def matrix(h,c):
        rs=[idx[t,h,c] for t in trials]
        a=np.array([[s[k] if s[k] is not None else np.nan for k in ['S2','b','C6','E8','guards']]+[float(v) for v in flags(s).values()]+[float(s['hits'][k] is True) for k in C.THRESHOLDS] for s in rs],float)
        counts=np.array([s['bins'] for s in rs],float);opp=np.array([[sum(s['opportunities'][a:b]) for a,b in BINS] for s in rs],float)
        return a,counts,opp
    complete_controls=all((t,h,True) in idx for t in trials for h in arms)
    cs=[False,True] if complete_controls else [False]
    matrices={(h,c):matrix(h,c) for h in arms for c in cs}
    comparisons=[((h,c),(4,c)) for h in arms if h!=4 for c in cs]+([((h,False),(h,True)) for h in arms] if complete_controls else [])
    out={}
    for left,right in comparisons:
        a,ac,ao=matrices[left];b,bc,bo=matrices[right];d=a-b
        draw=np.nanmean(d[take],axis=1);point=np.nanmean(d,axis=0)
        limits=np.nanquantile(draw,[.025,.975],axis=0,method='linear')
        item={name:dict(mean_difference=float(point[j]),central95=[float(limits[0,j]),float(limits[1,j])],valid_pairs=int(np.isfinite(d[:,j]).sum())) for j,name in enumerate(columns)}
        for j,name in enumerate(columns):
            if name.startswith('structure_') or name in flags(rows[0]):
                item[name]['count_difference']=int(np.nansum(d[:,j]));item[name]['count_central95']=[float(x*len(trials)) for x in item[name]['central95']]
        rates=ac[take].sum(axis=1)/ao[take].sum(axis=1)-bc[take].sum(axis=1)/bo[take].sum(axis=1)
        point_rates=ac.sum(axis=0)/ao.sum(axis=0)-bc.sum(axis=0)/bo.sum(axis=0);rl=np.quantile(rates,[.025,.975],axis=0,method='linear')
        item['pooled_bin_rate_differences']=[dict(difference=float(point_rates[i]),central95=[float(rl[0,i]),float(rl[1,i])]) for i in range(5)]
        out[f'H{left[0]}:{left[1]} minus H{right[0]}:{right[1]}']=item
    import hashlib
    return dict(status='RUN',resamples=resamples,seed=205000002,strata={lang:languages.count(lang) for lang in ['en','fi']},group_rule='all arms and controls carried together; whole trial; language stratified',resample_index_sha256=hashlib.sha256(take.astype('<i8').tobytes()).hexdigest(),comparisons=out,limits='percentile central95; descriptive after pilot selection; not family equivalence')

def validate(q,s):
    for body,(cipher,plain,tr) in enumerate(zip(q['S'],q['pt'],q['trace'])):
        k={**q['key']};h=q.get('h',4)
        got,g,states=scatter.run(k,cipher,h,True);equal(got,plain,'scatter_plain');equal(g,tr['guards'],'scatter_guards')
    windows=V.verify_structure_windows(q)
    counts,opp=scatter.lag_profile(q['S']);equal(counts,s['lag_counts'],'64counts');equal(opp,s['opportunities'],'64opp')
    numerics=V.measure(q,C.OPEN)
    for k,v in numerics.items():equal(v,s[k],k)
    bs=[sum(counts[a:b]) for a,b in BINS];os=[sum(opp[a:b]) for a,b in BINS]
    equal(V.expected_deviance(bs,os),s['shape'],'independent D66')
    for a,b in zip(scatter.marginals(bs,os),s['v5_marginals'].values()):equal(a,b,'marginal')
    return {'trial':q['trial'],'h':q.get('h',4),'control':q.get('control',False),'scatter_characters':sum(map(len,q['S'])),'all_64_lags':True,'scalars_C6_S2_E8_D66_v5':True,'structure_window_witnesses_checked':windows,'structure_dependency':'reported windows independently checked; detector completeness and card remain shared; saved statuses replayed'}
