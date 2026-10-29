"""Frozen exact-rational PAVA and binding source-copy capability test."""
from common import *
from fractions import Fraction as F
import collections
import csv
import math
import statistics

IDS=('TC','O3','Q4')

def frac(x):return F(x)
def show(x):return str(x.numerator)+'/'+str(x.denominator)

def isotonic(rows):
    by=collections.defaultdict(list)
    for q in rows:by[q['rank']].append(F(q['c'],10))
    assert by,'EMPTY_TRAINING'
    blocks=[]
    for x,ys in sorted(by.items()):
        blocks.append(dict(xs=[x],total=sum(ys),n=len(ys)))
        while len(blocks)>1 and blocks[-2]['total']/blocks[-2]['n']>blocks[-1]['total']/blocks[-1]['n']:
            b=blocks.pop();a=blocks.pop()
            blocks.append(dict(xs=a['xs']+b['xs'],total=a['total']+b['total'],n=a['n']+b['n']))
    knots=[(x,b['total']/b['n']) for b in blocks for x in b['xs']]
    return dict(knots=[[x,show(y)] for x,y in knots],blocks=[dict(xs=b['xs'],n=b['n'],mean=show(b['total']/b['n'])) for b in blocks],training_n=len(rows),x_range=[knots[0][0],knots[-1][0]])

def predict(model,x):
    knots=[(F(a),F(b)) for a,b in model['knots']]
    assert knots,'EMPTY_TRAINING'
    if x<=knots[0][0]:return knots[0][1]
    for (a,p),(b,q) in zip(knots,knots[1:]):
        if x<=b:return p+(q-p)*(x-a)/(b-a)
    return knots[-1][1]

def report_branch(model,x,q):
    if not model or not model.get('knots'):return dict(branch='EMPTY_TRAINING')
    if not isinstance(x,(int,F)) or x<0 or x>1026:return dict(branch='INVALID_COUNTS')
    v=predict(model,x)
    if x<model['x_range'][0] or x>model['x_range'][1]:
        return dict(branch='OUTSIDE_CALIBRATED_RANGE',interval=[0.,.5],diagnostic_projection=float(v),estimate=None)
    lo=max(F(0),v-q);hi=min(F(1,2),v+q)
    return dict(branch='INSIDE_NARROW' if hi-lo<=F(14,100) else 'INSIDE_WIDE',estimate=float(v),estimate_exact=show(v),interval=[float(lo),float(hi)],interval_exact=[show(lo),show(hi)])

def summary(rows,key='own_pred'):
    errs=[F(q[key])-F(q['c'],10) for q in rows]
    counts=collections.Counter(min(range(6),key=lambda c:(abs(F(q[key])-F(c,10)),c)) for q in rows)
    good=sum(abs(e)<=F(7,100) for e in errs)
    return dict(n=len(rows),within_07=good,accuracy=good/len(rows),MAE=float(sum(map(abs,errs))/len(rows)),bias=float(sum(errs)/len(rows)),median_prediction=float(statistics.median(F(q[key]) for q in rows)),confusion=[counts[k] for k in range(6)])

def rehearsal(scores):
    # Saved precheck rows are discarded from production fitting.
    models={id_:isotonic([q for q in scores if q['id']==id_]) for id_ in IDS}
    for id_,m in models.items():
        xs=[x for x,y in m['knots']];ys=[F(y) for x,y in m['knots']]
        assert ys==sorted(ys)
        for x,y in m['knots']:assert predict(m,x)==F(y)
        assert predict(m,xs[0]-1)==ys[0] and predict(m,xs[-1]+1)==ys[-1]
    # Hand oracle: ties pooled before PAVA, strict decrease, exact interpolation.
    toy=isotonic([dict(rank=1,c=1),dict(rank=1,c=3),dict(rank=2,c=1),dict(rank=3,c=5)])
    assert [F(y) for x,y in toy['knots']]==[F(1,6),F(1,6),F(1,2)]
    assert predict(toy,F(5,2))==F(1,3)
    branches={report_branch(toy,2,F(0))['branch'],report_branch(toy,2,F(1,2))['branch'],report_branch(toy,0,F(1,2))['branch'],report_branch(None,0,F(0))['branch'],report_branch(toy,-1,F(0))['branch'],'CAPABILITY_STOP'}
    assert branches=={'INSIDE_NARROW','INSIDE_WIDE','OUTSIDE_CALIBRATED_RANGE','EMPTY_TRAINING','INVALID_COUNTS','CAPABILITY_STOP'}
    save('ESTIMATOR_REHEARSAL.json',dict(status='PASS',saved_precheck_scores=len(scores),exact_tie_pava_interpolation=True,monotonic=True,all_delivery_branches=sorted(branches),production_credit=0))

def fit():
    clock('stage3_before_binding_fit')
    verify('PILOT_FREEZE.json')
    scores=[json.loads(s) for s in (GEN/'pilot_scores.jsonl').read_text().splitlines()]
    assert len(scores)==576
    assert all(sum(q['lag_counts'][:4])==q['S32'] for q in scores)
    assert all(q['opportunities32']==1152 for q in scores)
    training=[q for q in scores if q['split']=='train'];test=[q for q in scores if q['split']=='test']
    assert {q['group'] for q in training}.isdisjoint({q['group'] for q in test})
    assert {q['source_trial'] for q in training}.isdisjoint({q['source_trial'] for q in test})
    models={id_:isotonic([q for q in training if q['id']==id_]) for id_ in IDS}
    for q in test:
        q['own_pred']=show(predict(models[q['id']],q['rank']))
        q['TC_pred']=show(predict(models['TC'],q['rank']))
    cell=[]
    for id_ in IDS:
        for c in range(6):
            qs=[q for q in test if q['id']==id_ and q['c']==c]
            assert len(qs)==16
            cell.append(dict(id=id_,c=c/10,**summary(qs),TC_transfer=summary(qs,'TC_pred')))
    gate={str(c/10):next(q for q in cell if q['id']=='TC' and q['c']==c/10)['within_07']>=13 for c in (2,3,4)}
    passed=all(gate.values());bias=[]
    h=math.sqrt(math.log(2*12/.05)/(2*16))
    for id_ in ('O3','Q4'):
        for c in range(6):
            tc={q['group']:q for q in test if q['id']=='TC' and q['c']==c}
            alt={q['group']:q for q in test if q['id']==id_ and q['c']==c}
            diffs=[F(alt[g]['TC_pred'])-F(tc[g]['TC_pred']) for g in sorted(tc)]
            avg=sum(diffs)/len(diffs)
            bias.append(dict(id=id_,c=c/10,n=16,mean_paired_difference=float(avg),mean_exact=show(avg),max_abs=float(max(map(abs,diffs))),conditional_simultaneous95_Hoeffding=[max(-.5,float(avg)-h),min(.5,float(avg)+h)],half_width=h))
    intervals={}
    for id_ in IDS:
        groups=collections.defaultdict(list)
        for q in test:
            if q['id']==id_:groups[q['group']].append(abs(F(q['own_pred'])-F(q['c'],10)))
        maxima=[max(v) for k,v in sorted(groups.items())]
        assert len(maxima)==16 and all(len(v)==6 for v in groups.values())
        intervals[id_]=dict(q_exact=show(max(maxima)),q=float(max(maxima)),group_maxima_exact=[show(x) for x in maxima],nominal=.90,rank=16,n_groups=16,qualification='Finite-source empirical/group-exchangeability conditional, no natural-source guarantee')
    by_arm=[]
    for id_ in IDS:
        for arm in 'ABCDE':
            qs=[q for q in test if q['id']==id_ and q['arm']==arm]
            by_arm.append(dict(id=id_,arm=arm,**summary(qs)))
    diagnostics=[]
    for id_ in IDS:
        for c in range(6):
            qs=[q for q in scores if q['id']==id_ and q['c']==c]
            def avg(k):return sum(F(q[k]) for q in qs)/len(qs)
            diagnostics.append(dict(id=id_,c=c/10,n=32,T1_mean=float(avg('rank')/1027),rank_range=[min(q['rank'] for q in qs),max(q['rank'] for q in qs)],T2_mean=float(sum(F(q['P'],q['R']) if q['R'] else F(0) for q in qs)/32),T3_mean=float(avg('S32')/1152),T4_mean=float(sum(F(sum(q['lag_counts'][3:]),sum(q['lag_counts'])) if sum(q['lag_counts']) else F(0) for q in qs)/32)))
    save('MODELS.json',models);save('INTERVAL_RULE.json',intervals)
    save('PILOT.json',dict(status='CAPABILITY_PASS' if passed else 'CAPABILITY_STOP',capability_pass=passed,gate_by_c=gate,packets=576,training_packets=288,test_packets=288,cells=cell,mechanism_bias=bias,by_arm=by_arm,diagnostics=diagnostics,readable_text='None sought; only supplied synthetic plaintext',eye_evaluation='NOT_RUN pending Stage4 seal' if passed else 'NOT_RUN binding capability failure',feature='(R-J)/1027',tie_rule='exact rational pooled ties / strict-decrease PAVA / linear interpolation / endpoint clamp',bias_bound_interpretation='Simultaneous95% conditional independent-key Hoeffding for12 selected-source conditional means'))
    with (OUT/'HELDOUT.csv').open('w',newline='') as f:
        cols=['uid','group','source_trial','arm','language','id','c','R','J','rank','P','S32','own_pred','TC_pred']
        w=csv.DictWriter(f,cols,extrasaction='ignore');w.writeheader();w.writerows(test)
    save('STOP.json',dict(capability_pass=passed,Eye_evaluations=0,Eye_arrays_read=0,decision='Stage4 must be sealed before evaluating' if passed else 'Do not evaluate any Eye statistic or infer Eye copy bits'))
    clock('stage3_binding_fit_checkpoint_'+('PASS' if passed else 'STOP'))
    print(json.dumps(dict(capability_pass=passed,cells=cell,bias=bias),indent=2))

if __name__=='__main__':
    if sys.argv[1]=='fit':fit()
    elif sys.argv[1]=='rehearse':
        qs=[json.loads(s)['score'] for s in (GEN/'precheck_packets.jsonl').read_text().splitlines()]
        rehearsal(qs)
