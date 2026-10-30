"""Second consumer: reconstruct the published cell schema from saved vectors."""
import json,collections,time,pathlib
import numpy as np
from run import D,G,ARMS,SCOPES,write

def reconstruct(payload):
    blocks=collections.defaultdict(list)
    for x in payload['universe']:blocks[x['language'],str(x['book']['id'])].append(x['trial'])
    for k in blocks:blocks[k]=sorted(set(blocks[k]))
    order=[(*k,t) for k in sorted(blocks) for t in blocks[k]]; positions={v:i for i,v in enumerate(order)}
    resamples=np.zeros((2000,len(order)),np.uint16);random=np.random.default_rng(667)
    for k in sorted(blocks):
        places=[positions[(*k,t)] for t in blocks[k]];count=len(places)
        for draw in range(2000):resamples[draw,places]=np.bincount(random.integers(0,count,count),minlength=count)
    cells={};cross={}
    for scope in SCOPES:
        for arm in ARMS:
            cohort=[r for r in payload['records'] if r['scope']==scope and r['arm']==arm]
            w=resamples[:,[positions[r['language'],r['book'],r['trial']] for r in cohort]].astype(float)
            def interval(indicator,valid):
                denom=w@np.array(valid,float);num=w@np.array(indicator,float);idx=denom>0
                return np.quantile(num[idx]/denom[idx],[.025,.975]).tolist() if idx.any() else None
            for ref in ARMS:
                values=[r['values'][ref] for r in cohort];v=[x for x in values if x is not None];valid=[x is not None for x in values]
                def histogram(field):return dict(sorted(collections.Counter(str(x[field]) for x in v).items()))
                p_hist=[0]*6
                for x in v:
                    p=x['p'];p_hist[(0 if p==0 else 1 if p<.01 else 2 if p<.05 else 3 if p<.5 else 4 if p<1 else 5)]+=1
                rejection={}
                for threshold in (.05,.01):
                    indicator=[x is not None and x['p']<threshold for x in values];n=len(v);hits=sum(indicator)
                    rejection[str(threshold)]={'count':hits,'n':n,'fraction':hits/n if n else None,'bootstrap95':interval(indicator,valid)}
                cell={'n_targets':len(cohort),'undefined':len(values)-len(v),'reference_sizes':histogram('n'),'p_histogram_zero_0to01_01to05_05to5_5to1_1':p_hist,'outside_counts':histogram('outside'),'mid_tie_count':histogram('equal'),'calibration_counts_target_weighted':{str(i):sum(x['calibration'][i] for x in v) for i in range(17)},'rejection':rejection}
                for label,source in [('target_missing_features','target_missing'),('target_infinite_features','target_inf'),('reference_missing_features','ref_missing'),('reference_infinite_features','ref_inf')]:cell[label]=sum(x[source] for x in v)
                cells['|'.join((scope,arm,ref))]=cell
            for threshold in (.05,.01):
                labels=[]
                for r in cohort:
                    a=r['values']['R_6_3'];b=r['values']['K0']
                    labels.append('undefined' if a is None or b is None else '/'.join('reject' if x['p']<threshold else 'accept' for x in (a,b)))
                good=[x!='undefined' for x in labels]
                cross['|'.join((scope,arm,str(threshold)))]={'counts':dict(collections.Counter(labels)),'bootstrap95':{x:interval([y==x for y in labels],good) for x in ('accept/accept','accept/reject','reject/accept','reject/reject')}}
    return {'cells':cells,'cross_R_K':cross,'bootstrap_replicates':2000,'bootstrap_source_blocks':len(order),'bootstrap_conditions':'within language/book all source blocks, including no-target blocks; references fixed'}

def render(obj):
    out=['|Scope|Target|Reference|Targets|Undefined|p < .05|p < .01|','|---|---|---|---:|---:|---|---|']
    for scope in SCOPES:
        for target in ARMS:
            for reference in ARMS:
                c=obj['cells']['|'.join((scope,target,reference))]; fields=[scope,target,reference,str(c['n_targets']),str(c['undefined'])]
                for threshold in ('0.05','0.01'):
                    x=c['rejection'][threshold]
                    fields.append('undefined' if x['fraction'] is None else '%d/%d (%.4f; %.4f–%.4f)'%(x['count'],x['n'],x['fraction'],*x['bootstrap95']))
                out.append('|'+'|'.join(fields)+'|')
    return '\n'.join(out)+'\n'

if __name__=='__main__':
    t=time.monotonic();payload=json.loads((G/'vectors.json').read_text());destination=G/'second_consumer';destination.mkdir(exist_ok=False); result=reconstruct(payload);write(destination/'CONFUSION.json',result);(destination/'TABLES.md').write_text(render(result))
    assert result==json.loads((D/'CONFUSION.json').read_text()) and (destination/'TABLES.md').read_bytes()==(D/'TABLES.md').read_bytes()
    write(D/'SECOND_REBUILD.json',{'status':'PASS','cells':len(result['cells']),'cross_tabs':len(result['cross_R_K']),'bootstrap_draws':2000,'json_equality':'canonical exact','markdown_equality':'bytes exact','seconds':time.monotonic()-t})
    print('second rebuild PASS',time.monotonic()-t,flush=True)
