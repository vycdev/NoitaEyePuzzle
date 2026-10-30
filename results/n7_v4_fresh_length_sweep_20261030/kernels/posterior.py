"""Complete finite N5/N7 key posteriors; one sequential own child at a time."""
import collections
import datetime
import hashlib
import importlib.util
import itertools
import json
import math
import subprocess
import sys
import time
import types
from fractions import Fraction as F
from common import ROOT,REPO,canon,clock,digest,save
from prefix import coefficient
from source_bounds import parameters,old,source_entropy
from source_probability import probability
from likelihood_signature import signature

def vector_scorer(p):
    # Historical scorer is read-only. Its common import only needs load_old;
    # inject that dependency rather than executing historical IO/clock helpers.
    previous=sys.modules['common'];shim=types.ModuleType('common');shim.load_old=lambda:old
    sys.modules['common']=shim
    try:
        spec=importlib.util.spec_from_file_location('step157_likelihood_readonly',REPO/'results/soft_prior_crib_solver_20261029/objective.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    finally:sys.modules['common']=previous
    return module.SourcePrior(p)

def split(text,lens):
    out=[];start=0
    for length in lens:out.append(list(text[start:start+length]));start+=length
    assert start==len(text)
    return out

def decode_witness(n,ss,rr,pp):
    s=list(map(int,ss.split(',')));r=list(map(int,rr.split(',')));pairs=list(map(int,pp.split(',')))
    us=[];ps=[]
    for a in range(3):
        x,y=pairs[2*a:2*a+2];u=s.copy();u[x],u[y]=u[y],u[x];us.append(u);ps.append([[x,y]])
    assert sorted(s)==list(range(n)) and len(set(r))==3
    assert all(r[a] not in [us[a][x] for x in r] for a in range(3))
    return dict(n=n,a=3,m=1,deck=list(range(n)),S=s,read=r,actions=us,pairs=ps)

def aligned_distance(x,y):
    return min(sum(a!=perm[b] for a,b in zip(x,y)) for perm in itertools.permutations(range(3)))

def posterior(p,ct,stem,timeout):
    n=p['n'];lens=p['lengths'];flat=canon(x for row in ct for x in row);q=split(flat,lens)
    path=ROOT/f'generated/posterior/{stem}.input';path.parent.mkdir(parents=True,exist_ok=True)
    lines=[str(n)]+[' '.join(map(str,[len(row),*row])) for row in q]
    path.write_text('\n'.join(lines)+'\n');tsv=path.with_suffix('.tsv')
    child=subprocess.run([str(ROOT/'generated/posterior_enumerator'),str(path),str(tsv)],
                         capture_output=True,text=True,timeout=timeout,check=True)
    timing=json.loads(child.stderr);expected=math.comb(n-1,2)*(5640 if n==5 else 7225344)
    assert timing['key_combinations_containing_first_label']==expected
    masses=collections.defaultdict(F);witnesses={};raw_counts=0
    for line in tsv.read_text().splitlines():
        state,encoded,count,ss,rr,pp=line.split('\t');state=int(state);count=int(count)
        text=tuple(map(int,encoded));key=decode_witness(n,ss,rr,pp)
        assert old.encode(key,split(text,lens))==q
        # Every term is exactly its factorized prior mass, with sorted-reader
        # probability. coefficient() includes1/54 for the prefix source, undone.
        masses[text]+=count*coefficient(n,state)*54/math.comb(n,3)
        witnesses.setdefault(text,key);raw_counts+=count
    assert raw_counts==timing['complete_keys']
    scorer=vector_scorer(p);positive={};max_error=0.;likelihood_cache={}
    for text,keymass in masses.items():
        bodies=split(text,lens);sig=signature(bodies)
        if sig not in likelihood_cache:
            source=probability(p,bodies)
            # Zero support has an exhaustive latent-geometry certificate.
            # The frozen protocol requires independent replay of positive
            # classes; v1 additionally replayed all zero classes unnecessarily.
            score=scorer.score_text(tuple(map(tuple,bodies))) if source else -math.inf
            likelihood_cache[sig]=source,score
        else:source,score=likelihood_cache[sig]
        if source:
            exactlog=math.log(source.numerator)-math.log(source.denominator)
            error=abs(exactlog-(score+math.log(6)));max_error=max(max_error,error)
            assert error<1e-9,(stem,error)
            positive[text]=keymass*source
        else:assert score==-math.inf,(stem,'source support mismatch')
    assert positive,'No positive source witness: enumeration/likelihood failure'
    z=sum(positive.values());weights={t:v/z for t,v in positive.items()}
    entropy=-math.fsum(float(v)*(math.log(v.numerator)-math.log(v.denominator))/math.log(2)
                       for v in weights.values())
    maximum=max(weights.values());best=min(t for t,v in weights.items() if v==maximum)
    radius=sum(lens)//50
    ball={};upper={}
    for x in weights:
        distances={y:aligned_distance(x,y) for y in weights}
        ball[x]=sum(v for y,v in weights.items() if distances[y]<=radius)
        upper[x]=sum(v for y,v in weights.items() if distances[y]<=2*radius)
    ballmax=max(ball.values());center=min(t for t,v in ball.items() if v==ballmax)
    ballupper=max(upper.values())
    # Any nonempty radius-r ball contains a support point; every other member
    # lies in its2r ball. Thus this upper bound includes zero-prior centers too.
    # Lower bound has an explicit legal exact-re-encryption center certificate.
    assert old.encode(witnesses[center],split(center,lens))==q
    result=dict(N=n,lengths=lens,total=sum(lens),radius=radius,
        physical_census=timing,complete_plaintext_classes=len(masses),positive_classes=len(weights),
        conditional_entropy=entropy,Bayes_class_value=float(maximum),Bayes_class_exact=str(maximum),
        ball_lower=float(ballmax),ball_upper=float(ballupper),ball_lower_exact=str(ballmax),
        ball_upper_exact=str(ballupper),posterior98_attainable=ballmax>=F(49,50),
        posterior98_unattainable=ballupper<F(49,50),source_validation_max_log_error=max_error,
        distinct_source_factor_signatures=len(likelihood_cache),
        canonical_ciphertext=q,selected_center=center,selected_key=witnesses[center],
        normalized_weights=[dict(plaintext=t,posterior=str(v),key=witnesses[t]) for t,v in sorted(weights.items())],
        marginal_named_q_probability=str(z),input_sha256=digest(path),coefficient_sha256=digest(tsv))
    save(f'generated/posterior/{stem}.json',result)
    return result

def make_case(n,scale,tag):
    p=parameters(n,scale);packet,answer=old.plant(p,tag)
    return p,packet['ciphertext'],answer

def grade(result,answer,ct):
    true=canon(x for row in answer['plaintext'] for x in row)
    assert any(tuple(w['plaintext'])==true for w in result['normalized_weights'])
    # Convert the canonical named output witness to the planted named output.
    labels=[]
    for row in ct:
        for x in row:
            if x not in labels:labels.append(x)
    labels+=sorted(set(range(result['N']))-set(labels))
    key={**result['selected_key'],'deck':labels}
    center=tuple(result['selected_center']);assert old.encode(key,split(center,result['lengths']))==ct
    d=aligned_distance(true,center)
    return dict(selected_accuracy=1-d/len(true),selected_distance=d,
                exact_reencryption=True,certified_equivalent=True)

def compact(result,tag,scale,seconds,grading):
    return dict(tag=tag,N=result['N'],scale=scale,L=result['total'],seconds=seconds,
        positive_classes=result['positive_classes'],complete_classes=result['complete_plaintext_classes'],
        H_conditional=result['conditional_entropy'],Bayes_class=result['Bayes_class_value'],
        ball_lower=result['ball_lower'],ball_upper=result['ball_upper'],
        attainable=result['posterior98_attainable'],unattainable=result['posterior98_unattainable'],
        source_log_error=result['source_validation_max_log_error'],**grading)

def bounded_summary(values,B,delta=1e-4):
    m=len(values);mean=sum(values)/m
    rad=B*math.sqrt(math.log(2/delta)/(2*m))
    # Distribution-free extrema/tolerance bounds. With confidence1-delta,
    # at least delta**(1/m) of the population lies above the sample minimum;
    # likewise below its maximum. Allocate separate delta to each event.
    coverage=delta**(1/m)
    low=max(0.,mean-rad,min(values)*coverage)
    high=min(B,mean+rad,max(values)+(B-max(values))*(1-coverage))
    return dict(mean=mean,interval=[low,high],m=m,failure_upper=3*delta)

def main():
    begin=time.monotonic();clock('exact_posterior_extension_before')
    plan_path=ROOT/'POSTERIOR_SAMPLE_PLAN.json'
    if plan_path.exists():
        plan=json.loads(plan_path.read_text());samples={int(k):v for k,v in plan['samples'].items()}
        original=json.loads((ROOT/'POSTERIOR_FREEZE.json').read_text())
        begin=json.loads((ROOT/'START.json').read_text())['monotonic']+original['checkpoint']['awake_seconds']
        save('POSTERIOR_MEMO_AMENDMENT.json',dict(
            reason='Exact sufficient-signature memoization; no model/prior/score/selection/sample/budget change. Zero likelihood is exhaustively certified by latent geometry; independent vector replay remains for every positive signature/class as required. Original worker interrupted through its own exec session during vector validation; completed sealed cases reused. Pause and replay time remain charged to original4800s.',
            original_code_sha256=digest(ROOT/'generated/frozen_posterior_v1.py'),
            amended_code_sha256=digest(ROOT/'posterior.py'),
            signature_code_sha256=digest(ROOT/'likelihood_signature.py'),
            samples=samples,checkpoint=clock('posterior_memo_resume')))
        assert digest(ROOT/'generated/frozen_posterior_v1.py')==original['owned']['posterior.py']
    else:
        samples=None
    files=['POSTERIOR_PROTOCOL.json','posterior.cpp','posterior.py','source_probability.py']
    if samples is None:save('POSTERIOR_FREEZE.json',dict(owned={x:digest(ROOT/x) for x in files},
        historical_objective=digest(REPO/'results/soft_prior_crib_solver_20261029/objective.py'),
        checkpoint=clock('posterior_before_performance_pilot')))
    pilot_times={5:[],7:[]}
    for n,scale,index in (() if samples is not None else ((5,1,0),(5,4,2),(7,1,3),(7,4,5))):
        start=time.monotonic();p,ct,ans=make_case(n,scale,197100000+index*10000)
        result=posterior(p,ct,f'pilot_N{n}_scale{scale}',4800-(time.monotonic()-begin))
        grade(result,ans,ct)
        seconds=time.monotonic()-start;pilot_times[n].append(seconds)
        print(json.dumps(dict(stage='posterior_performance_pilot',N=n,scale=scale,seconds=seconds)),flush=True)
    if samples is None:samples={}
    for n,budget in (() if samples else ((5,1200),(7,3000))):
        limit=min(512,int(budget/(3*max(pilot_times[n]))))
        assert limit>=(32 if n==5 else 16),'Performance forecast cannot fit extension budget'
        samples[n]=2**int(math.log2(limit))
    if not plan_path.exists():save('POSTERIOR_SAMPLE_PLAN.json',dict(samples=samples,pilot_seconds=pilot_times,
        note='Counts chosen only from completed elapsed times, before opening pilot posterior summaries or fresh generation.',
        checkpoint=clock('posterior_sample_counts_frozen')))
    rows=[]
    previous={}
    if (ROOT/'POSTERIOR_PROGRESS.json').exists():
        previous={r['tag']:r for r in json.loads((ROOT/'POSTERIOR_PROGRESS.json').read_text())['rows']}
    for cell,(n,scale) in enumerate(itertools.product((5,7),(1,2,4))):
        for sample in range(samples[n]):
            elapsed=time.monotonic()-begin
            assert elapsed<4800,'Extra4800s computation cap'
            start=time.monotonic();tag=197400000+cell*10000+sample
            p,ct,ans=make_case(n,scale,tag)
            result_path=ROOT/f'generated/posterior/case{tag}.json'
            if result_path.exists():
                result=json.loads(result_path.read_text())
            else:result=posterior(p,ct,f'case{tag}',4800-elapsed)
            # Posterior file has been sealed before per-case planted grading.
            seal=digest(ROOT/f'generated/posterior/case{tag}.json')
            row=compact(result,tag,scale,time.monotonic()-start,grade(result,ans,ct));row['posterior_seal']=seal
            if tag in previous:
                assert row['posterior_seal']==previous[tag]['posterior_seal']
                row=previous[tag]
            rows.append(row)
            if sample%16==15:
                save('POSTERIOR_PROGRESS.json',dict(completed=len(rows),rows=rows,
                     checkpoint=clock(f'posterior_N{n}_scale{scale}_sample{sample+1}')))
                print(json.dumps(dict(stage='posterior_progress',N=n,scale=scale,done=sample+1,of=samples[n],elapsed=time.monotonic()-begin)),flush=True)
        save(f'POSTERIOR_CELL_N{n}_scale{scale}.json',dict(rows=[r for r in rows if r['N']==n and r['scale']==scale]))
    summaries=[]
    scaling=json.loads((ROOT/'SCALING.json').read_text())
    for n,scale in itertools.product((5,7),(1,2,4)):
        subset=[r for r in rows if r['N']==n and r['scale']==scale]
        B=scaling['key_penalties'][str(n)]['bits'];h=source_entropy(parameters(n,scale))
        hc=bounded_summary([r['H_conditional'] for r in subset],B)
        bs=bounded_summary([r['Bayes_class'] for r in subset],1)
        bl=bounded_summary([r['ball_lower'] for r in subset],1)
        bu=bounded_summary([r['ball_upper'] for r in subset],1)
        summaries.append(dict(N=n,scale=scale,m=len(subset),H_conditional=hc,
           MI_full_bits=[max(0,h['H_P_lower']-hc['interval'][1]-1e-8),h['H_P_upper']-hc['interval'][0]+1e-8],
           Bayes_class=bs,Bayes_98ball=[bl['interval'][0],bu['interval'][1]],
           witnessed_attainment=sum(r['attainable'] for r in subset),
           witnessed_nonattainment=sum(r['unattainable'] for r in subset),
           selected_98_accuracy=sum(r['selected_accuracy']>=.98 for r in subset),
           conditional_entropy_max=max(r['H_conditional'] for r in subset),
           positive_class_max=max(r['positive_classes'] for r in subset)))
    save('POSTERIOR_SUMMARY.json',dict(status='PASS:complete exact finite posteriors',cells=summaries,
       cases=len(rows),rows=rows,extra_seconds=time.monotonic()-begin,
       confidence_failure_upper=sum(12e-4 for _ in summaries),
       checkpoint=clock('exact_posterior_extension_checkpoint')))
    print(json.dumps(dict(stage='posterior_complete',cases=len(rows),cells=summaries)))

if __name__=='__main__':main()
