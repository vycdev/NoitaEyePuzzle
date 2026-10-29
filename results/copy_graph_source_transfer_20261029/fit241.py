"""Exact frozen calibration and grouped descriptive summaries; no Eye mode."""
from common241 import *
from fractions import Fraction as F
from collections import defaultdict,Counter
import bisect,csv,math,random,statistics
IDS=('TC','O3','Q4');CONDS='IABCDE'
def exact(x):return str(x.numerator)+'/'+str(x.denominator)
def pava(qs):
    pool=defaultdict(list)
    for q in qs:pool[q['score']['rank']].append(F(q['c'],10))
    if not pool:raise ValueError('EMPTY_TRAINING')
    blocks=[]
    for x,ys in sorted(pool.items()):
        blocks.append(([x],sum(ys),len(ys)))
        while len(blocks)>1 and blocks[-2][1]*blocks[-1][2]>blocks[-1][1]*blocks[-2][2]:
            b=blocks.pop();a=blocks.pop();blocks.append((a[0]+b[0],a[1]+b[1],a[2]+b[2]))
    return {'knots':[[x,exact(s/n)] for xs,s,n in blocks for x in xs],'blocks':[{'xs':xs,'sum':exact(s),'n':n,'mean':exact(s/n)} for xs,s,n in blocks],'n':len(qs)}
def predict(m,x):
    ks=m['knots'];xs=[z[0] for z in ks];j=bisect.bisect_left(xs,x)
    if j==0:return F(ks[0][1])
    if j==len(ks):return F(ks[-1][1])
    a,p=ks[j-1];b,q=ks[j];return F(p)+(F(q)-F(p))*F(x-a,b-a)
def summarize(qs,field='pred'):
    assert qs;errs=[F(q[field])-F(q['c'],10) for q in qs];n=len(errs)
    counts=[sum(min(range(6),key=lambda j:(abs(F(q[field])-F(j,10)),j))==c for q in qs) for c in range(6)]
    rk=sorted(q['score']['rank'] for q in qs)
    return {'n':n,'within_07':sum(abs(e)<=F(7,100) for e in errs),'MAE':float(sum(map(abs,errs))/n),'MAE_exact':exact(sum(map(abs,errs))/n),'bias':float(sum(errs)/n),'bias_exact':exact(sum(errs)/n),'confusion':counts,'rank_min':rk[0],'rank_q25':float(statistics.quantiles(rk,n=4,method='inclusive')[0]),'rank_median':float(statistics.median(rk)),'rank_q75':float(statistics.quantiles(rk,n=4,method='inclusive')[2]),'rank_max':rk[-1],'rank_mean':sum(rk)/n,'T_mean':sum(rk)/n/1027}
def load_checked(path):
    try:q=json.loads(Path(path).read_text())
    except FileNotFoundError:return 'MISSING_INPUT'
    except (ValueError,UnicodeError):return 'CORRUPT_INPUT'
    return q

def finalize(qs,bootstrap=True):
    expected=4032
    if not qs:raise ValueError('EMPTY_TRAINING')
    training=[q for q in qs if q['split']=='train' and q['condition']=='I'];held=[q for q in qs if q['split']=='test']
    assert len(qs)==expected and len(training)==576 and len(held)==3456,'INVALID_PACKET'
    assert {q['group'] for q in training}==set(range(32)) and {q['group'] for q in held}==set(range(32,64))
    models={m:pava([q for q in training if q['id']==m]) for m in IDS}
    for q in held:q['pred']=exact(predict(models['TC'],q['score']['rank']));q['own_pred']=exact(predict(models[q['id']],q['score']['rank']))
    cells=[];lookup={}
    for cond in CONDS:
        for m in IDS:
            for c in range(6):
                v=sorted([q for q in held if (q['condition'],q['id'],q['c'])==(cond,m,c)],key=lambda q:q['group']);assert len(v)==32 and Counter(q['language'] for q in v)=={'en':16,'fi':16}
                z=dict(condition=cond,id=m,c=c/10,**summarize(v));cells.append(z);lookup[(cond,m,c)]=v
    gates=[dict(condition=cond,id=m,counts=[next(z['within_07'] for z in cells if (z['condition'],z['id'],z['c'])==(cond,m,c/10)) for c in (2,3,4)]) for cond in CONDS for m in IDS]
    for z in gates:z['pass_each']=all(x>=26 for x in z['counts'])
    own=[dict(id=m,c=c/10,**summarize(lookup['I',m,c],'own_pred')) for m in IDS for c in range(6)]
    mech=[];source=[]
    for cond in CONDS:
        for m in IDS[1:]:
            for c in range(6):
                alt=lookup[cond,m,c];base=lookup[cond,'TC',c];d=[F(a['pred'])-F(b['pred']) for a,b in zip(alt,base)]
                mech.append(dict(condition=cond,id=m,c=c/10,n=32,mean=float(sum(d)/32),mean_exact=exact(sum(d)/32),max_abs=float(max(map(abs,d))),_diffs=list(map(float,d))))
    for cond in 'ABCDE':
        for m in IDS:
            for c in range(6):
                a=lookup[cond,m,c];b=lookup['I',m,c];d=[F(x['pred'])-F(y['pred']) for x,y in zip(a,b)]
                source.append(dict(condition=cond,id=m,c=c/10,n=32,mean_prediction_difference=float(sum(d)/32),mean_exact=exact(sum(d)/32),mean_rank_difference=sum(x['score']['rank']-y['score']['rank'] for x,y in zip(a,b))/32,_diffs=list(map(float,d))))
    if bootstrap:
        r=random.Random(241000000);draws=[[r.randrange(32) for j in range(32)] for b in range(2000)]
        def interval(v):
            s=sorted(sum(v[j] for j in draw)/32 for draw in draws);return [s[49],s[1949]]
        for z in cells:
            v=lookup[z['condition'],z['id'],round(z['c']*10)];e=[float(F(q['pred'])-F(q['c'],10)) for q in v]
            z['conditional_group_bootstrap95']={'accuracy':interval([int(abs(F(q['pred'])-F(q['c'],10))<=F(7,100)) for q in v]),'MAE':interval(list(map(abs,e))),'bias':interval(e)}
        for z in mech+source:z['conditional_group_bootstrap95']=interval(z['_diffs'])
    for z in mech+source:z.pop('_diffs')
    return dict(status='COMPLETE_CAPABILITY_PASS' if next(g for g in gates if g['condition']=='I' and g['id']=='TC')['pass_each'] else 'COMPLETE_CAPABILITY_MISS',models=models,cells=cells,gates=gates,own_mechanism_independent_secondary=own,paired_mechanism_bias=mech,paired_source_bias=source,packets=len(qs),train_packets=len(training),test_packets=len(held),resampling_unit='group',bootstrap_replicates=2000 if bootstrap else 0,interval_qualification='Pointwise descriptive conditional on fixed empirical book library/source law and frozen trained curves; not a library- or natural-language-general guarantee.',Eye_evaluations=0),held

def rehearse():
    clock('stage2_before_fit_and_finalizer_rehearsal')
    toy=pava([dict(c=c,score={'rank':x}) for x,c in [(1,1),(1,3),(2,1),(3,5)]])
    assert [F(y) for x,y in toy['knots']]==[F(1,6),F(1,6),F(1,2)] and predict(toy,F(5,2))==F(1,3)
    assert predict(toy,-1)==F(1,6) and predict(toy,99)==F(1,2)
    instr=list(rows('instrument.jsonl'));train=[];test=[]
    for q in instr:
        if q['name'].startswith('ideal|'):
            _,sp,g,c=q['name'].split('|');q.update(split=sp,group=int(g),c=int(c));(train if sp=='train' else test).append(q)
    m=pava(train);ideal={str(c/10):sum(abs(predict(m,q['score']['rank'])-F(c,10))<=F(7,100) for q in test if q['c']==c) for c in (2,3,4)};assert all(x>=26 for x in ideal.values())
    # The full production finalizer is exercised on artificial rows of exact known rank.
    fake=[dict(split='train' if g<32 else 'test',group=g,condition=cond,id=m,language='en' if g%2==0 else 'fi',c=c,score={'rank':[0,103,205,308,411,514][c]}) for g in range(64) for cond in ('I' if g<32 else CONDS) for m in IDS for c in range(6)]
    a,_=finalize(fake,False);assert a['status']=='COMPLETE_CAPABILITY_PASS' and all(z['within_07']==32 for z in a['cells'])
    bad=[dict(q,score={'rank':0}) for q in fake];b,_=finalize(bad,False);assert b['status']=='COMPLETE_CAPABILITY_MISS'
    branches=['COMPLETE_CAPABILITY_PASS','COMPLETE_CAPABILITY_MISS','OUTSIDE_RANGE_ENDPOINT_CLAMP']
    p=GEN/'rehearsal_missing.json';assert not p.exists() and load_checked(p)=='MISSING_INPUT';branches.append('MISSING_INPUT')
    p=GEN/'rehearsal_corrupt.json';p.write_text('{broken');assert load_checked(p)=='CORRUPT_INPUT';branches.append('CORRUPT_INPUT')
    for data,wanted in [([], 'EMPTY_TRAINING'),(fake[:-1],'INVALID_PACKET')]:
        try:finalize(data,False);assert False
        except (AssertionError,ValueError) as e:assert wanted in str(e);branches.append(wanted)
    p=GEN/'rehearsal_export_obstacle';p.write_text('file, not a directory')
    try:(p/'out.json').write_text('x');assert False
    except OSError:branches.append('EXPORT_FAILURE')
    def deadline_guard(elapsed):
        if elapsed>=12600:raise TimeoutError('DEADLINE_STOP')
    try:deadline_guard(12600)
    except TimeoutError:branches.append('DEADLINE_STOP')
    # Exercise exact same JSON and CSV exporters before production.
    save('generated/rehearsal_report.json',a)
    with (GEN/'rehearsal_export.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(a['cells'][0]));w.writeheader();w.writerows(a['cells'])
    assert json.loads((GEN/'rehearsal_report.json').read_text())==a
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',branches=branches,ideal_heldout_counts=ideal,ideal_n_per_c=32,interpretation='Instrument capability only, not natural-source power',exact_ties_interpolation_endpoints=True,full_finalizer_rows=len(fake)))
    clock('stage2_finalizer_rehearsal_checkpoint_PASS')
def fit():
    clock('stage3_before_frozen_fit');verify('FREEZE.json');assert read('VALIDATION_PRODUCTION.json')['status']=='PASS'
    a,h=finalize(list(rows('production_scores.jsonl')));save('RESULTS.json',a)
    with (GEN/'heldout_predictions.jsonl').open('w') as f:
        for q in h:f.write(json.dumps(q)+'\n')
    with (OUT/'CELLS.csv').open('w',newline='') as f:
        ks=[k for k in a['cells'][0] if k!='conditional_group_bootstrap95'];w=csv.DictWriter(f,ks,extrasaction='ignore');w.writeheader();w.writerows(a['cells'])
    clock('stage3_fit_checkpoint_'+a['status'])
if __name__=='__main__':rehearse() if sys.argv[1]=='rehearse' else fit()
