"""Ordered miss finder, frozen pilot, development and fresh rung."""
import json,math,os,random,time
from common import ROOT,save,clock,digest,history
from experiment448 import generate,generate_null,run_A,select,seal,grade,read,gains,make_output
from language436 import anonymous_score
from verify349 import grade as physical_grade

def verdict(p0=True,regime=True,power=True,devA=None,devB=None,count=8,rung=None):
    if not p0:return 'PRIOR_MISSPECIFIED'
    if not regime:return 'NO_POSTERIOR_REGIME'
    if not power:return 'ORACLE_CANNOT_SEPARATE'
    if rung is True:return 'RUNG_C PASS'
    if count==8 and devB>=6 and devB>=devA+2:return 'DEV_ONLY'
    if devB>devA:return 'PRIOR_HELPS_PARTIAL'
    return 'NO_GAIN'

def readability(tag,arms):
    """One fixed complete order0-shuffle reference per packet, shared by arms."""
    model=read('generated/language_model.json');packet=read(f'generated/solver/packet{tag}.input.json');lengths=packet['params']['lengths'];length=sum(lengths)
    r=random.Random(448800000+tag-448000000)
    from experiment448 import OLD
    books=read('SOURCE_DESIGN.json')['books'];bookid=r.choice(books)['book']
    book=json.loads((OLD/f'generated/evaluator/book{bookid}.json').read_text())['tokens'];start=r.randrange(len(book)-length+1);reference=book[start:start+length]
    scores=[]
    for _ in range(200):
        shuffled=reference.copy();r.shuffle(shuffled)
        scores.append(anonymous_score(model,history().split(shuffled,lengths),5)/length)
    scores.sort();pos=.99*199;lo=math.floor(pos);hi=math.ceil(pos);cut=scores[lo]+(scores[hi]-scores[lo])*(pos-lo)
    result={};details={}
    for arm in arms:
        text=read(f'generated/solver/{arm}{tag}.output.json')['selected_text']
        score=anonymous_score(model,text,5)/length if text is not None else None
        result[arm]=score is not None and score>cut;details[arm]=dict(complete=text is not None,per_char_book_log2=score)
    return dict(readable=result,details=details,threshold_log2_per_char=cut,shuffles=200,reference_book=bookid,reference_window=start,
        rule='Strictly exceed linear99th percentile of200 order0 shuffles of one independent mapped heldout book window of total packet length; split at original body boundaries; pooled six-global-name raw book order5 score per char. One common threshold for all arms; complete witness required.')

def find_regime():
    clock('MISS_REGIME_before');assert read('P0.json')['status']=='PASS';rows=[];chosen=None
    for fi,f in enumerate((.6,.4,.25)):
        clock(f'finder_f{f}_before');tags=list(range(448100000+fi*4,448100004+fi*4));costs=[]
        for tag in tags:generate(tag,f)
        seal(f'FINDER_f{f}_INPUT_SEAL',[ROOT/f'generated/solver/packet{tag}.input.json' for tag in tags])
        for tag in tags:
            before=time.monotonic();run_A(tag)
            packet=read(f'generated/solver/packet{tag}.input.json');res=read(f'generated/solver/case{tag}.output.json')
            save(f'generated/solver/A{tag}.output.json',make_output(packet,res,'A',read('generated/language_model.json')))
            save(f'generated/solver/A_BALL{tag}.output.json',dict(selected_key=res['selected_key'],selected_text=res['selected_text']))
            costs.append(dict(tag=tag,seconds=time.monotonic()-before));print(json.dumps(dict(stage='MISS_REGIME',f=f,**costs[-1])),flush=True)
            save('MISS_REGIME_PROGRESS.json',dict(completed_f=rows,current_f=f,costs=costs,checkpoint=clock(f'finder{tag}_checkpoint')))
        seal(f'FINDER_f{f}_OUTPUT_SEAL',[ROOT/f'generated/solver/{arm}{tag}.output.json' for tag in tags for arm in ('A','A_BALL')])
        plants=[]
        for tag in tags:
            mapgrade=grade(tag,'A');ball=physical_grade(tag,read(f'generated/solver/A_BALL{tag}.output.json'),f'A_BALL{tag}')
            ball['miss_cause']=None if ball['success'] else ('POSTERIOR' if mapgrade['planted_class_discovered'] else 'DISCOVERY')
            plants.append(dict(tag=tag,A_original98ball=ball,A_MAP=mapgrade))
        success=sum(r['A_original98ball']['success'] for r in plants)
        misses={k:sum(r['A_original98ball']['miss_cause']==k for r in plants) for k in ('DISCOVERY','POSTERIOR')}
        qualifies=success<=2 and misses['POSTERIOR']>=2
        rows.append(dict(f=f,lengths=read(f'generated/solver/packet{tags[0]}.input.json')['params']['lengths'],A_successes=success,A_MAP_successes=sum(r['A_MAP']['success'] for r in plants),misses=misses,qualifies=qualifies,plants=plants,costs=costs))
        save('MISS_REGIME.json',dict(status='FOUND' if qualifies else 'SEARCHING',rows=rows,chosen_f=f if qualifies else None,checkpoint=clock(f'finder_f{f}_checkpoint')))
        if qualifies:chosen=f;break
    save('MISS_REGIME.json',dict(status='FOUND' if chosen else 'NO_POSTERIOR_REGIME',rows=rows,chosen_f=chosen,
        scale='Keep opening through clock opens[b]; L_new=opens[b]+1+floor(f*(L_old-opens[b]-1)). All forks/motif geometry/edits/BE/reset tree unchanged.',
        regime_rule='Original34998%ball <=2/4 with>=2POSTERIOR misses; classMAP also reported. A only; no B2 or oracle scoring during finder.',checkpoint=clock('MISS_REGIME_checkpoint')))
    return chosen

def rehearse():
    from report448 import render
    cases=[(dict(p0=False),'PRIOR_MISSPECIFIED'),(dict(regime=False),'NO_POSTERIOR_REGIME'),(dict(power=False),'ORACLE_CANNOT_SEPARATE'),
        (dict(devA=4,devB=6),'DEV_ONLY'),(dict(devA=4,devB=6,rung=True),'RUNG_C PASS'),(dict(devA=4,devB=5),'PRIOR_HELPS_PARTIAL'),(dict(devA=5,devB=5),'NO_GAIN')]
    for kw,want in cases:
        assert verdict(**kw)==want
        assert want in render(dict(verdict=want,diagnosis={'rows':[]},p0={},finder={},pilot={},dev={},rung={},clock={}))
    # Reuse fresh P0 certificates to verify all selection/grading branches;
    # these are calibration, never pilot/development/rung claims.
    r=read('P0.json')['rows'];assert r
    existing=next((x for x in r if x['arms']['A']['exact_reencryption']),None);assert existing
    from solver270 import legal,physical
    tag=existing['tag'];packet=read(f'generated/solver/packet{tag}.input.json');ans=read(f'generated/evaluator/packet{tag}.answer.json')
    assert legal(ans['key']) and physical(ans['key'],ans['plaintext'])==packet['ciphertext']
    missing=physical_grade(tag,dict(selected_key=None,selected_text=None),'rehearsal_missing448');assert not missing['success']
    exact=physical_grade(tag,dict(selected_key=ans['key'],selected_text=ans['plaintext']),'rehearsal_exact448');assert exact['success'] and exact['distance']==0
    # Rehearse actual complete/no-complete readability on calibration outputs;
    # no new plant and no pilot information is used.
    save(f'generated/solver/REHEARSAL_MISSING{tag}.output.json',dict(selected_text=None,selected_key=None))
    rd=readability(tag,['A','B2','REHEARSAL_MISSING'])
    assert not rd['readable']['REHEARSAL_MISSING'] and not rd['details']['REHEARSAL_MISSING']['complete']
    assert rd['details']['A']['complete']
    assert not(1.>1.);assert 1.01>1.
    save('REHEARSAL.json',dict(status='PASS',verdict_branches=7,report_branches=7,physical_exact_and_missing=True,calibration_tag=tag,
        readability_complete_and_strict_threshold=True,readability_rehearsal=rd,checkpoint=clock('REHEARSAL_checkpoint')))

def freeze(f):
    clock('FREEZE_before');rehearse()
    protocol=dict(chosen_f=f,pilot=list(range(448200000,448200004)),development=list(range(448300000,448300008)),rung=list(range(448400000,448400008)),
        selection='ClassMAP witness for A/B2/O; lexicographic tie. A uses exact Fractions, B2/O Float64 log weights. Original34998%ball separately graded.',
        A='349 search/source/TC masses, min2 max4 independent60s native seeds, .8 bootstrap stop, whole-case420s.',
        B2='Same catalogue and conditional key-class masses. Exact latent source variable elimination with frozen pooled order5 book Markov windows and exact349 manufacturing channels; six global namings. No cribs.',
        O='Pilot only: naive order5 ngram trained on own planted nine-body text; same classMAP and TC masses. Input-only A/B2 outputs sealed before oracle reads own text. Null uses ordinary book LM.',
        readability='Complete selected witness AND per-char pooled six-name raw book score >linear99th percentile200order0shuffles of independently sampled book-class window at same total length and body boundaries. Same threshold all arms. Seed448800000+tag-448000000.',
        pilot_power='At least1/3 A_MAP misses becomes O98%success; null unreadable in every arm.',
        dev_pass='B2>=6/8 and B2>=A+2; stage outputs sealed across all plants before grading.',rung_pass='B2>=3/4 at98% with exact physical re-encryption/residual certificates and0/4 B2 readable nulls; report A.',
        forecast='2*maximum pilot case seconds*16 must fit with1800s spare; else SHORTENED development>=4 that fits, no rung without full8 DEV PASS.',
        success='Global anonymous symbol alignment>=98%; legal planted and selected full keys each physically reencrypt all9messages; residual coordinates and both full witnesses certify ciphertext equivalence.',
        null='349: first7ciphertext labels retained then uniformN-1excluding previous, no redraw.',actual_input=False,owner_gate_credit=0,workers=1,
        seeds='All new seeds448000000+; no418/425 products.',checkpoint=clock('FREEZE_protocol_checkpoint'))
    save('PROTOCOL.json',protocol)
    files=['source448.py','experiment448.py','campaign448.py','report448.py','common.py','solver270.py','prior270.py','solver349.py','solver_single349.py','pool349.py','verify349.py','search349.cpp','V4_PROTOCOL.json','language436.py','SOURCE_DESIGN.json','generated/language_model.json','generated/search349','PROTOCOL.json','REHEARSAL.json']
    save('FREEZE.json',dict(files={f:digest(ROOT/f) for f in files},checkpoint=clock('FREEZE_before_fresh_pilot')))

def assert_freeze():
    for f,h in read('FREEZE.json')['files'].items():assert digest(ROOT/f)==h,f

def run_stage(name,plants,nulls,f,oracle=False):
    assert_freeze();clock(name+'_before');start=time.monotonic();costs=[]
    for tag in plants:generate(tag,f)
    for i,tag in enumerate(nulls):generate_null(tag,plants[i%len(plants)])
    tags=plants+nulls;arms=['A','B2']+(['O'] if oracle else [])
    seal(name+'_INPUT_SEAL',[ROOT/f'generated/solver/packet{t}.input.json' for t in tags])
    for tag in tags:
        before=time.monotonic();run_A(tag);select(tag,oracle);save(f'generated/solver/readability{tag}.json',readability(tag,arms))
        costs.append(dict(tag=tag,seconds=time.monotonic()-before));save(name+'_PROGRESS.json',dict(costs=costs,checkpoint=clock(f'{name}{tag}_checkpoint')))
        print(json.dumps(dict(stage=name,**costs[-1])),flush=True)
    seal(name+'_OUTPUT_SEAL',[ROOT/f'generated/solver/{arm}{tag}.output.json' for tag in tags for arm in arms]+[ROOT/f'generated/solver/readability{tag}.json' for tag in tags])
    rows=[]
    for tag in plants:
        ar={arm:grade(tag,arm) for arm in arms};ball=physical_grade(tag,read(f'generated/solver/A_BALL{tag}.output.json'),f'A_BALL{tag}')
        rows.append(dict(tag=tag,arms=ar,B2_gain_bits=gains(ar),A_original98ball=ball))
    nrows=[dict(tag=t,**read(f'generated/solver/readability{t}.json')) for t in nulls]
    out=dict(status='COMPLETE',plants=len(plants),nulls=len(nulls),rows=rows,null_rows=nrows,successes={a:sum(r['arms'][a]['success'] for r in rows) for a in arms},
        nulls_readable={a:sum(r['readable'][a] for r in nrows) for a in arms},A_original_ball_successes=sum(r['A_original98ball']['success'] for r in rows),costs=costs,seconds=time.monotonic()-start,checkpoint=clock(name+'_checkpoint'))
    save(name+'.json',out);return out

def notrun(names,reason):
    for name in names:save(name+'.json',dict(status='NOT RUN',blocker=reason))

def main():
    assert read('P0.json')['status']=='PASS'
    # Freeze finder rule before its first fresh plant.
    save('FINDER_PLAN.json',dict(f=[.6,.4,.25],plants_per_f=4,tags=list(range(448100000,448100012)),rule='First f where original349 ball<=2/4 and>=2posterior misses. No B2/O.',code_sha256=digest(ROOT/'campaign448.py'),checkpoint=clock('finder_frozen')))
    f=find_regime()
    if f is None:
        notrun(['FREEZE','PILOT','DEVELOPMENT','RUNG'],'Binding Stage1: no posterior miss regime; no later plants generated.')
        save('VERDICT.json',dict(verdict='NO_POSTERIOR_REGIME',checkpoint=clock('research_checkpoint')));return
    freeze(f);pilot=run_stage('PILOT',list(range(448200000,448200003)),[448200003],f,True)
    rescued=sum(not r['arms']['A']['success'] and r['arms']['O']['success'] for r in pilot['rows']);power=rescued>=1 and all(x==0 for x in pilot['nulls_readable'].values())
    pilot.update(status='PASS' if power else 'ORACLE_CANNOT_SEPARATE',oracle_rescues=rescued,power_pass=power);save('PILOT.json',pilot)
    if not power:
        notrun(['DEVELOPMENT','RUNG'],'Binding pilot oracle/null power check failed; no later plants generated.')
        save('VERDICT.json',dict(verdict='ORACLE_CANNOT_SEPARATE',checkpoint=clock('research_checkpoint')));return
    c=clock('forecast_before_development');cost=2*max(x['seconds'] for x in pilot['costs']);available=c['remaining_seconds']-1800;full=16*cost<=available
    count=8 if full else min(8,int(available/cost));save('FORECAST.json',dict(mode='FULL' if full else 'SHORTENED',doubled_pilot_cost=cost,full16_case_cost=16*cost,development_count=count,remaining=c['remaining_seconds'],reserve=1800))
    if count<4:
        notrun(['DEVELOPMENT','RUNG'],'Hard time limit: doubled pilot forecast cannot fit4development cases with30minute reserve.')
        save('VERDICT.json',dict(verdict='DEV_ONLY',qualification='Pilot only; no DEV PASS. Hard time limit.',checkpoint=clock('research_checkpoint')));return
    dev=run_stage('DEVELOPMENT',list(range(448300000,448300000+count)),[],f);a,b=dev['successes']['A'],dev['successes']['B2'];passed=count==8 and b>=6 and b>=a+2
    dev.update(status='PASS' if passed else 'FAIL',mode='FULL' if full else 'SHORTENED');save('DEVELOPMENT.json',dev);rpass=None
    if passed:
        c=clock('rung_forecast_before')
        if c['remaining_seconds']-1800>=cost*8:
            rung=run_stage('RUNG',list(range(448400000,448400004)),list(range(448400004,448400008)),f);rpass=rung['successes']['B2']>=3 and rung['nulls_readable']['B2']==0
            rung['status']='PASS' if rpass else 'FAIL';save('RUNG.json',rung)
        else:notrun(['RUNG'],'Hard time limit: doubled pilot forecast cannot fit8rung cases and30minute reserve.')
    else:notrun(['RUNG'],'Binding DEV PASS not met; no rung plants or nulls generated.')
    save('VERDICT.json',dict(verdict=verdict(devA=a,devB=b,count=count,rung=rpass),checkpoint=clock('research_checkpoint')))

if __name__=='__main__':
    try:os.nice(10)
    except PermissionError:pass
    main()
