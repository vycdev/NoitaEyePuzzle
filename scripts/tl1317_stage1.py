"""Clock-estimator matrix, controls, answer-free selection and diagnostics."""
from tl1317_common import *
from tl1317_estimator import grade,observations
import numpy as np
CUTOFFS=[16,32,64,None]
def tag_for(i):return f's1_{i}_{("en","en","fi","fi")[i]}_unknown'
def invoke(p,tag,T,seconds,noiseless=False):
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');write(ip,p)
    args=[PY,'-B',str(ROOT/'scripts/tl1317_estimator.py'),str(ip),str(op),'all' if T is None else str(T),str(seconds)]
    if noiseless:args+=['--noiseless']
    native(args,seconds+30,capture_output=True,text=True)
    return read(op),pin(op)
def run():
    elapsed=clock('stage1_before',launch=True)
    assert read(R/'STAGE0.json')['status']=='PASS'
    dump('PROTOCOL',dict(utc=utc(),stage1_start_awake_seconds=elapsed,stage1_limit_seconds=3600,cutoffs=CUTOFFS,fit='Normalized complex phase synchronization; exact-inlier Hungarian refinement from spectral plus12 fixed random starts; CP-SAT weighted modular max-consensus with distinct N and readers, reader0=0 and reader0-1 outside bank; all variables remain free.',weights='max(1,round(1000 exp(-4t/43))); duplicate(glyph,letter,time) triples get one vote',budgets=dict(full=90,mask75=30,shifted=30,noiseless=30),selection='For each plant choose cutoff maximizing weighted inliers / total edge weight minus 0.5*70/edge_count, using observations only; all cutoff grades also reported. No truth-based estimator/cutoff selection.',success='At a common cutoff, >=20/27 readers and >=30/43 names after one shared global rotation in>=3/4 plants; no plaintext or gate credit.',masks='Exactly770/1027 known positions, independent random samples with seed131775000+i*10+mask; two masks shared across all cutoffs',wrong_alignment='Cyclically shift supplied text by17 within each message; ciphertext/time unchanged',grade='Shared rotation maximizes reader+name hits; report both marginal maxima too. Random baseline distribution includes best-rotation selection.',synthetic_only=True,code=[pin(ROOT/'scripts'/s) for s in ('tl1317_common.py','tl1317_estimator.py','tl1317_stage1.py')]))
    controls=[];coverage=[]
    for i in range(4):
        clock('stage1_noiseless_'+str(i));p=read(G/'inputs'/(tag_for(i)+'.json'));ans=read(G/'answers'/(tag_for(i)+'.json'))
        identity=dict(ans['key'],T=[list(range(43)) for _ in range(27)])
        counts=collections.Counter(x for row in p['crib'] for x in row)
        coverage.append(dict(plant=i,letters_present=len(counts),absent_letters=[x for x in range(27) if not counts[x]],scope='Absent readers are unidentifiable from clock equations, even with identity moves. Main estimator still uses original text.'))
        # Full coordinate correctness requires every letter to be observed.
        # A uniform synthetic control checks this without revealing a reader
        # to the estimator. These diagnostic identity moves need not satisfy
        # the no-double law and are not certified L1249 recovery plants.
        rng=random.Random(131700000+i)
        pt=[[rng.randrange(27) for _ in range(m)] for m in L]
        pt[0][:27]=list(range(27))
        pure=dict(p,crib=pt,ciphertext=encrypt(pt,identity,43))
        out,sealed=invoke(pure,f'noiseless_{i}',None,30,True);g=grade(out,identity,43)
        controls.append(dict(plant=i,grade=g,sealed=sealed,cp_status=out['cp_status'],all_readers_present=27,control_seed=131700000+i,identity_moves_diagnostic_only=True))
        assert g['readers']==27 and g['names']==43,('NOISELESS_FAILURE',i,g)
    dump('NOISELESS',dict(status='PASS',rows=controls,original_text_coverage=coverage,original_precheck=read(R/'NOISELESS_ORIGINAL_PRECHECK.json')));checkpoint('stage1_noiseless_pass')
    # Seal each estimate before grading. These are development plants already
    # revealed in1313; this is procedural separation, not a fresh blind cohort.
    selections=[]
    for arm in ('whole','mask0','mask1','shifted'):
        for i in range(4):
            p=read(G/'inputs'/(tag_for(i)+'.json'));p=dict(p,crib=[row[:] for row in p['crib']])
            if arm.startswith('mask'):
                mask=int(arm[-1]);known=set(random.Random(131775000+i*10+mask).sample(range(1027),770));offset=0
                for row in p['crib']:
                    for t in range(len(row)):
                        if offset+t not in known:row[t]=None
                    offset+=len(row)
            elif arm=='shifted':p['crib']=[row[17:]+row[:17] for row in p['crib']]
            for T in CUTOFFS:
                elapsed=clock(f'stage1_{arm}_{i}_{T}')
                assert elapsed-read(R/'PROTOCOL.json')['stage1_start_awake_seconds']<3500,'STAGE1_TIME_LIMIT'
                seconds=90 if arm=='whole' else 30;tag=f'est_{arm}_{i}_{T or "all"}'
                out,sealed=invoke(p,tag,T,seconds)
                selections.append(dict(plant=i,arm=arm,cutoff=T,output=sealed))
                write(R/'ESTIMATE_SEALS.json',dict(utc=utc(),rows=selections))
                print('SEALED',tag,'score',out['objective'],'/',out['edge_weight'],'cp',out['cp_status'],flush=True)
            checkpoint(f'estimator_{arm}_{i}')
    rows=[];noise=[];baselines=[]
    for i in range(4):
        p=read(G/'inputs'/(tag_for(i)+'.json'));ans=read(G/'answers'/(tag_for(i)+'.json'));key=ans['key'];N=inverse(key['q'])
        # Historical evenly-spaced readers; original random-name native start
        # is a separate historical selection, not a known fixed card layout.
        hist=read(G/'outputs'/(tag_for(i)+'.json'))
        baselines.append(dict(plant=i,even_readers=grade(dict(readers=p['readers'],N=list(range(43))),key,43),historical_unknown_selection=grade(dict(readers=hist['key']['readers'],N=inverse(hist['key']['q'])),key,43),names_identity_start='Diagnostic identity permutation;1313 actually shuffled names then smoothed with its evenly-spaced readers.'))
        for T in CUTOFFS:
            edges=observations(p,T);clean=sum((N[g]-key['readers'][a]-t)%43==0 for g,a,t,w in edges)
            noise.append(dict(plant=i,cutoff=T,unique_relations=len(edges),clean_relations=clean,clean_fraction=clean/len(edges),distinct_letters=len({a for g,a,t,w in edges}),distinct_glyphs=len({g for g,a,t,w in edges})))
    for s in selections:
        out=read(ROOT/s['output']['path']);assert pin(ROOT/s['output']['path'])==s['output'];key=read(G/'answers'/(tag_for(s['plant'])+'.json'))['key']
        rows.append(dict(plant=s['plant'],arm=s['arm'],cutoff=s['cutoff'],grade=grade(out,key,43),objective=out['objective'],edge_weight=out['edge_weight'],edges=out['edges'],seconds=out['seconds'],cp_status=out['cp_status'],cp_bound=out['cp_bound']))
    # Rotation optimization inflates chance above the naive1-reader/1-name
    # fixed-rotation expectation: quantify it instead of claiming a null break.
    rng=random.Random(1317999);chance=[]
    for _ in range(1000):
        key=dict(readers=rng.sample(range(43),27),q=rng.sample(range(43),43));est=dict(readers=rng.sample(range(43),27),N=rng.sample(range(43),43));chance.append(grade(est,key,43))
    chance_summary={k:dict(mean=float(np.mean([r[k] for r in chance])),q95=float(np.quantile([r[k] for r in chance],.95)),max=max(r[k] for r in chance)) for k in ('readers','names','reader_marginal_max','name_marginal_max')}
    passes=[]
    for T in CUTOFFS:
        rr=[r for r in rows if r['arm']=='whole' and r['cutoff']==T]
        passes.append(dict(cutoff=T,passed=sum(r['grade']['readers']>=20 and r['grade']['names']>=30 for r in rr)))
    success=any(p['passed']>=3 for p in passes)
    dump('STAGE1',dict(status='PASS' if success else 'FAIL_STOP',rows=rows,passes_by_cutoff=passes,noiseless=controls,baselines=baselines,true_relation_diagnostics=noise,chance_after_rotation=chance_summary,scope='Same revealed development plants; no fresh validation or owner gate credit. Marginal rotation maxima do not substitute for joint-coordinate success.'))
    checkpoint('stage1_'+('pass' if success else 'fail_stop'))
    print('STAGE1','PASS' if success else 'FAIL_STOP',passes,flush=True)
if __name__=='__main__':run()
