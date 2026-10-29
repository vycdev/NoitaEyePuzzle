"""Post-pilot repair rehearsal only. Does not rerun the pilot or score new saved queries."""
import os
for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[key]='1'
import bisect, collections, datetime, hashlib, json, math, random, statistics
from pathlib import Path
import run as primary
P=Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
D=(1,-1,1,-1)

def independent_fit(rows):
    n=len(rows); output=[]
    for j in range(4):
        freq=collections.Counter(r['values'][j] for r in rows); xs=sorted(freq); below=0; probs=[]
        for x in xs:
            probs.append((below+freq[x]/2)/n); below+=freq[x]
        output.append((xs,probs,n))
    return output

def independent_score(v,model):
    total=0.0
    for x,(xs,ps,n),sign in zip(v,model,D):
        if len(xs)==1: continue
        k=bisect.bisect_right(xs,x)
        if k==0: p=ps[0]
        elif k==len(xs): p=ps[-1]
        else:
            a=(x-xs[k-1])/(xs[k]-xs[k-1]); p=(1-a)*ps[k-1]+a*ps[k]
        total+=sign*statistics.NormalDist().inv_cdf(min(1-.5/(n+1),max(.5/(n+1),p)))
    return total

def valid(v):
    return isinstance(v,list) and len(v)==4 and all(isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x) for x in v)

def score_record(uid,v,model,cal):
    if not valid(v): return {'uid':uid,'status':'MISSING_INPUT','values':v}
    s=primary.trans(v,model); return {'uid':uid,'status':'SCORED','values':v,'direction':list(D),'score':s,'numerator':primary.numerator(s,cal),'denominator':len(cal)+1}

def verify(record,uid,v,model,cal):
    assert record['uid']==uid and record['values']==v
    if not valid(v): assert record=={'uid':uid,'status':'MISSING_INPUT','values':v}; return
    assert record['status']=='SCORED' and record['direction']==list(D)
    s=independent_score(v,model); num=1+sum(x>=s for x in cal)
    assert abs(record['score']-s)<1e-12 and record['numerator']==num and record['denominator']==len(cal)+1

def export(status,records):
    # Exercise original finalizer and add explicit, serializable status/output contract.
    if status=='ALL_PASS':
        assert records and all(r['status']=='SCORED' for r in records)
        result=primary.finalize('PASS',{'records':records})
    else:
        assert status in ('CAPABILITY_STOP','DISCREPANCY','MISSING_INPUT')
        result=primary.finalize(status)
    return json.loads(json.dumps(result,allow_nan=False))

def decision_export(own,shift,q4,records):
    if any(r['status']!='SCORED' for r in records): return export('MISSING_INPUT',None)
    rejected=[r['numerator']*100<=r['denominator'] for r in records]
    if own!=0 or shift<52 or q4<52: return export('CAPABILITY_STOP',None)
    if not all(0<r['numerator']<=r['denominator'] for r in records): return export('DISCREPANCY',None)
    out=export('ALL_PASS',records); out['rejected_at_alpha']=rejected; return out

def expect_reject(call):
    try: call()
    except AssertionError: return
    raise AssertionError('corruption was not rejected')

def main():
    started=datetime.datetime.now(datetime.timezone.utc).isoformat()
    # Duplicate endpoints, linear interior, both extrapolation tails and constant columns.
    rows=[{'values':[x,5,2*x,.5]} for x in [0,0,1,2,2,2]]
    m=primary.fit(rows); im=independent_fit(rows); assert m==im
    for v in [[-100,5,-100,.5],[0,5,0,.5],[.5,5,1,.5],[2,5,4,.5],[100,5,100,.5],[1,500,2,-1]]:
        assert abs(primary.trans(v,m)-independent_score(v,im))<1e-12
    assert primary.trans([-100,5,-100,.5],m)==primary.trans([0,5,0,.5],m)
    assert primary.trans([100,5,100,.5],m)==primary.trans([2,5,4,.5],m)
    assert m[0][1]==[1/6,2.5/6,4.5/6]
    cal=[independent_score(r['values'],im) for r in rows]
    r=score_record('fixture',[.5,5,1,.5],m,cal);verify(r,'fixture',r['values'],im,cal)
    for field,value in [('uid','wrong'),('values',[.6,5,1,.5]),('direction',[-1,-1,1,-1]),('numerator',r['numerator']+1)]:
        bad=dict(r);bad[field]=value;expect_reject(lambda:verify(bad,'fixture',[.5,5,1,.5],im,cal))
    for v in [[None,1,2,3],[float('nan'),1,2,3],[float('inf'),1,2,3],[1,2,3], [True,1,2,3]]:
        # JSON has no finite representation for NaN/inf, so exports identify the missing status only.
        miss=score_record('missing',v,m,cal);verify(miss,'missing',v,im,cal)
    missing_export=export('MISSING_INPUT',None)
    # 99 calibration entries permit an exact 1/100 score at the alpha boundary.
    assert primary.numerator(100.,list(range(99)))==1
    assert primary.numerator(98.,list(range(99)))==2
    assert primary.numerator(100.,list(range(99)))/100 <= .01
    assert primary.numerator(98.,list(range(99)))/100 > .01
    assert primary.numerator(7,[7,7,0])==3
    exports={status:export(status,None) for status in ('CAPABILITY_STOP','DISCREPANCY','MISSING_INPUT')}
    exports['ALL_PASS']=decision_export(0,52,52,[r]); assert exports['ALL_PASS']['status']=='PASS'
    boundary=dict(r,numerator=1,denominator=100); above=dict(r,numerator=2,denominator=100)
    assert decision_export(0,52,52,[boundary,above])['rejected_at_alpha']==[True,False]
    assert decision_export(0,51,52,[r])['status']=='CAPABILITY_STOP'
    assert decision_export(0,52,52,[dict(r,numerator=0)])['status']=='DISCREPANCY'
    assert decision_export(0,52,52,[{'status':'MISSING_INPUT'}])['status']=='MISSING_INPUT'
    assert all(exports[s]['main']=='NOT_RUN' for s in ('CAPABILITY_STOP','DISCREPANCY','MISSING_INPUT'))
    # Reconstruct original saved calibration only; independently compute both floors.
    saved=[json.loads(x) for x in (G/'selected.jsonl').open()]; lookup={x['uid']:x for x in saved}; splits=json.loads((P/'SPLITS.json').read_text()); train=[lookup[x] for x in splits['train']]; calibr=[lookup[x] for x in splits['calibration']]; model=independent_fit(train); ic=[independent_score(x['values'],model) for x in calibr]
    maximum=[max(xs) if d>0 else min(xs) for (xs,ps,n),d in zip(model,D)]; feasible=independent_score(maximum,model); floor=(1+sum(x>=feasible for x in ic))/(len(ic)+1)
    original=json.loads((P/'PREPARATION.json').read_text());assert abs(floor-original['actual_floor'])<1e-15 and 1/(len(ic)+1)==original['arithmetic_floor']
    scored=[json.loads(x) for x in (G/'scored.jsonl').open()]; discrepancies=[];ambiguous=[]
    for x in scored:
        s=independent_score(x['values'],model)
        if abs(s-x['score'])>=1e-12: discrepancies.append([x['kind'],x['uid'],'score'])
        if 'numerator' in x:
            num=1+sum(c>=s for c in ic)
            if num!=x['numerator']: discrepancies.append([x['kind'],x['uid'],'numerator',num,x['numerator']])
            for j,c in enumerate(ic):
                if abs(c-s)<=1e-12:
                    original_c=scored[j]['score']
                    if (c>=s)!=(original_c>=x['score']): ambiguous.append([x['kind'],x['uid'],calibr[j]['uid']])
    assert not discrepancies and not ambiguous
    result={'start_utc':started,'end_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'purpose':'post-pilot rehearsal; cannot qualify or authorize the original pilot retroactively','duplicate_midpoints':m[0][1],'boundary_constant_interpolation':True,'missing_vectors_tested':5,'exact_alpha_numerator_denominator':[1,100],'inclusive_ties_numerator':3,'corruption_rejections':['identity','coordinate','direction','numerator'],'exports':exports,'independent_saved_calibration':len(ic),'independent_arithmetic_floor':1/(len(ic)+1),'independent_attainable_floor':floor,'all_record_scores_checked':len(scored),'numerator_or_score_discrepancies':discrepancies,'float_order_ambiguities':ambiguous,'pilot_rerun':False,'main':'NOT_RUN','reason':'pre-registered moderate-shift and Q4 binding thresholds failed'}
    (P/'CONTINUATION_REHEARSAL.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
if __name__=='__main__':main()
