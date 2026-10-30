"""Rebuild cell summaries from serialized decisions, with fixed reference sets."""
import collections, json, pathlib
import numpy as np
from run import D,G,ARMS,SCOPES,write

def reduce_vectors(records,universe):
    strata=collections.defaultdict(set)
    for r in universe:strata[r['language'],str(r['book']['id'])].add(r['trial'])
    ids=[(lang,book,t) for (lang,book),trials in sorted(strata.items()) for t in sorted(trials)]
    index={k:i for i,k in enumerate(ids)}; weights=np.zeros((2000,len(ids)),dtype=np.uint16);rng=np.random.default_rng(667)
    for key,trials in sorted(strata.items()):
        positions=[index[(*key,t)] for t in sorted(trials)];n=len(positions)
        for b in range(2000):
            draws=rng.integers(n,size=n);weights[b,positions]=np.bincount(draws,minlength=n)
    cells={}; cross={}
    def histogram(vals):return dict(sorted(collections.Counter(str(x) for x in vals).items()))
    def interval(num,den):
        valid=den>0
        return np.quantile(num[valid]/den[valid],[.025,.975]).tolist() if valid.any() else None
    for scope in SCOPES:
        for arm in ARMS:
            rr=[r for r in records if r['scope']==scope and r['arm']==arm];ww=weights[:,[index[r['language'],r['book'],r['trial']] for r in rr]].astype(float)
            for ref in ARMS:
                vv=[r['values'][ref] for r in rr];valid=[v for v in vv if v is not None];den=ww@np.array([v is not None for v in vv],dtype=float);rejections={}
                for threshold in (.05,.01):
                    hits=np.array([v is not None and v['p']<threshold for v in vv],dtype=float); count=int(hits.sum());n=len(valid)
                    rejections[str(threshold)]={'count':count,'n':n,'fraction':count/n if n else None,'bootstrap95':interval(ww@hits,den)}
                bins=[0]*6
                for v in valid:
                    p=v['p'];i=0 if p==0 else 1 if p<.01 else 2 if p<.05 else 3 if p<.5 else 4 if p<1 else 5;bins[i]+=1
                cells['|'.join((scope,arm,ref))]={'n_targets':len(rr),'undefined':len(vv)-len(valid),'reference_sizes':histogram(v['n'] for v in valid),'p_histogram_zero_0to01_01to05_05to5_5to1_1':bins,'outside_counts':histogram(v['outside'] for v in valid),'target_missing_features':sum(v['target_missing'] for v in valid),'target_infinite_features':sum(v['target_inf'] for v in valid),'reference_missing_features':sum(v['ref_missing'] for v in valid),'reference_infinite_features':sum(v['ref_inf'] for v in valid),'mid_tie_count':histogram(v['equal'] for v in valid),'calibration_counts_target_weighted':{str(i):sum(v['calibration'][i] for v in valid) for i in range(17)},'rejection':rejections}
            for threshold in (.05,.01):
                labels=[]
                for r in rr:
                    a,b=(r['values'][k] for k in ('R_6_3','K0'))
                    labels.append('undefined' if a is None or b is None else ('reject' if a['p']<threshold else 'accept')+'/'+('reject' if b['p']<threshold else 'accept'))
                den=ww@np.array([v!='undefined' for v in labels],float); intervals={}
                for label in ('accept/accept','accept/reject','reject/accept','reject/reject'):intervals[label]=interval(ww@np.array([v==label for v in labels],float),den)
                cross['|'.join((scope,arm,str(threshold)))]={'counts':dict(collections.Counter(labels)),'bootstrap95':intervals}
    return {'cells':cells,'cross_R_K':cross,'bootstrap_replicates':2000,'bootstrap_source_blocks':len(ids),'bootstrap_conditions':'within language/book all source blocks, including no-target blocks; references fixed'}

def table(summary):
    lines=['|Scope|Target|Reference|Targets|Undefined|p < .05|p < .01|','|---|---|---|---:|---:|---|---|']
    for scope in SCOPES:
        for arm in ARMS:
            for ref in ARMS:
                c=summary['cells']['|'.join((scope,arm,ref))]
                def fmt(v):return 'undefined' if v['fraction'] is None else f"{v['count']}/{v['n']} ({v['fraction']:.4f}; {v['bootstrap95'][0]:.4f}–{v['bootstrap95'][1]:.4f})"
                lines.append('|'+'|'.join([scope,arm,ref,str(c['n_targets']),str(c['undefined']),fmt(c['rejection']['0.05']),fmt(c['rejection']['0.01'])])+'|')
    return '\n'.join(lines)+'\n'

def discrepancies(a,b,path=''):
    if type(a)!=type(b):return [(path,a,b)]
    if isinstance(a,dict):
        return [(path+'/'+k,a.get(k,'<missing>'),b.get(k,'<missing>')) for k in sorted(a.keys()^b.keys())]+[x for k in sorted(a.keys()&b.keys()) for x in discrepancies(a[k],b[k],path+'/'+k)]
    if isinstance(a,list):
        if len(a)!=len(b):return [(path+'/length',len(a),len(b))]
        return [x for i,(v,w) in enumerate(zip(a,b)) for x in discrepancies(v,w,path+'/'+str(i))]
    return [] if a==b else [(path,a,b)]
