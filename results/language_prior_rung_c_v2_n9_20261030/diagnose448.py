"""Post-seal analysis of exactly the two 436 pilot catalogues."""
import collections,itertools,json,math,time
import numpy as np
from common import ROOT,REPO,save,clock,digest,canon,history
from language436 import PERMS
from experiment448 import OLD,generate,read,logfraction
from source448 import Source,lse,toy_tests

GROUPS=['background','motif','BE','edit','fork','opening']

def per_origin(model,bodies,origin):
    scores=np.zeros((6,6))
    for k,perm in enumerate(PERMS):
        for b,body in enumerate(bodies):
            context=0
            for t,x in enumerate(body):
                n=min(5,t+1);code=3*context+perm[x]
                scores[k,GROUPS.index(origin[b][t])]+=model['log2_tables'][n-1][code]
                context=code%3**min(4,t+1)
    return scores

def logposterior(logw,index):return logw[index]-lse(logw)

def main():
    clock('DIAGNOSIS_before');start=time.monotonic();hist=history();model=read('generated/language_model.json')
    pinfiles=['common.py','solver270.py','prior270.py','solver349.py','solver_single349.py','pool349.py','verify349.py','search349.cpp','V4_PROTOCOL.json','language436.py','SOURCE_DESIGN.json','LM_ENTROPY.json','generated/language_model.json','generated/search349']
    for f in pinfiles:assert digest(ROOT/f)==digest(OLD/f),f
    save('KERNEL_PINS.json',dict(status='PASS',files={f:digest(ROOT/f) for f in pinfiles}))
    rows=[];uniform=dict(log2_tables=[[math.log2(1/3)]*(3**n) for n in range(1,6)])
    uniformsource=Source(uniform);newsource=Source(model);unit=toy_tests();checks=[]
    for tag in (436100000,436100001):
        packet,ans,origin=generate(tag,persist=False)
        stored=json.loads((OLD/f'generated/evaluator/packet{tag}.answer.json').read_text())
        assert ans['plaintext']==stored['plaintext'] and ans['key']==stored['key'] and ans['attempts']==stored['attempts']
        result=json.loads((OLD/f'generated/solver/case{tag}.output.json').read_text());p=packet['params']
        true=canon(x for b in ans['plaintext'] for x in b);index=next(i for i,r in enumerate(result['classes']) if tuple(r['plaintext'])==true)
        mass=[logfraction(r['class_mass']) for r in result['classes']];source=[logfraction(r['source']) for r in result['classes']]
        contrib=np.asarray([per_origin(model,hist.split(r['plaintext'],p['lengths']),origin) for r in result['classes']])
        a=[m+s for m,s in zip(mass,source)];initial=logposterior(a,index)
        stages=[];prior=logposterior(mass,index);stages.append(dict(component='remove_A_joint_source',posterior_bits=prior-initial,truth_log2_posterior=prior))
        current=np.repeat(np.asarray(mass)[:,None],6,axis=1)
        for g,name in enumerate(GROUPS):
            current+=contrib[:,:,g]
            marginal=[lse(v)-math.log2(6) for v in current];post=logposterior(marginal,index)
            stages.append(dict(component=name,posterior_bits=post-prior,truth_log2_posterior=post));prior=post
        oldB=json.loads((OLD/f'generated/solver/B{tag}.output.json').read_text())
        oldA=json.loads((OLD/f'generated/solver/A{tag}.output.json').read_text())
        assert abs(math.log2(oldB['class_rows'][index]['posterior'])-prior)<1e-8
        assert abs(math.log2(oldA['class_rows'][index]['posterior'])-initial)<1e-8
        mapping={};order=[]
        for x in (x for b in ans['plaintext'] for x in b):
            if x not in mapping:mapping[x]=len(mapping);order.append(x)
        actual=PERMS.index(tuple(order))
        named=[]
        for k,perm in enumerate(PERMS):
            named.append(dict(perm=perm,planted_naming=k==actual,truth_log2_likelihood=float(contrib[index,k].sum()),truth_log2_posterior=logposterior(current[:,k].tolist(),index),truth_origin_log2=dict(zip(GROUPS,contrib[index,k].tolist()))))
        b_named_true=logposterior(current[:,actual].tolist(),index)
        naming=dict(named=named,planted_naming=PERMS[actual],six_name_truth_log2_posterior=prior,
            fixed_planted_name_truth_log2_posterior=b_named_true,marginal_minus_fixed_posterior_bits=prior-b_named_true,
            truth_naming_posteriors=[2**(v-lse(contrib[index].sum(axis=1))) for v in contrib[index].sum(axis=1)])
        for i in sorted({0,index,len(result['classes'])-1}):
            b=hist.split(result['classes'][i]['plaintext'],p['lengths'])
            got=uniformsource.score(p,b);want=source[i]
            assert got==want or abs(got-want)<1e-9,(tag,i,got,want)
            checks.append(dict(tag=tag,index=i,uniform_log2_error=got-want if math.isfinite(got) else None,both_zero_support=not math.isfinite(got)))
        startB=time.monotonic();b2scores=[]
        for i,r in enumerate(result['classes']):
            b2scores.append(mass[i]+newsource.score(p,hist.split(r['plaintext'],p['lengths'])))
            if i%100==99:print(json.dumps(dict(stage='historical_B2',tag=tag,classes=i+1,seconds=time.monotonic()-startB)),flush=True)
        b2post=logposterior(b2scores,index);b2gain=b2post-initial
        save(f'generated/analysis/historical{tag}.B2.json',dict(scores=[v if math.isfinite(v) else None for v in b2scores],truth_index=index))
        rows.append(dict(tag=tag,classes=len(result['classes']),origin_counts=dict(collections.Counter(x for b in origin for x in b)),
            A_truth_log2_posterior=initial,B_truth_log2_posterior=prior,B_drop_bits=prior-initial,
            sequential_attribution=stages,naming=naming,B2_truth_log2_posterior=b2post,B2_gain_bits=b2gain,B2_seconds=time.monotonic()-startB))
        save('DIAGNOSIS_PROGRESS.json',dict(rows=rows,checkpoint=clock(f'diagnosis{tag}_checkpoint')))
    save('DIAGNOSIS.json',dict(status='COMPLETE',rows=rows,DP_unit_tests=unit,uniform_frozen349_checks=checks,
        attribution='Exact telescoping posterior attribution: first remove coupled A source; then add six origin groups in declared order, summing six namings after each group. Origin labels come only from deterministic replay of sealed historical plants. Context includes earlier tokens of any origin. Group values are order-dependent, not causal fractions; coupled A source is explicitly separate. No origin labels enter B2.',
        B2_model='Exact variable elimination under the order5 Markov window surrogate of436; literal plant windows are sampled from heldout books and are not exactly Markov. Original edits/forks/geometry/rejection retained.',seconds=time.monotonic()-start,checkpoint=clock('DIAGNOSIS_checkpoint')))
    print(json.dumps(dict(stage='DIAGNOSIS',rows=[dict(tag=r['tag'],drop=r['B_drop_bits'],B2_gain=r['B2_gain_bits']) for r in rows])),flush=True)

if __name__=='__main__':
    import os
    try:os.nice(10)
    except PermissionError:pass
    main()
