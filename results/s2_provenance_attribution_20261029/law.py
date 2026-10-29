"""Predeclared occupancy approximations; no output labels enter predict().

For decks D,E, Delta=D^-1 E. An equality is Delta(r_b)=r_a.
Uniform equal readers give F/83. Uniform DISTINCT readers give
(83-F)/(83*82). A total fixed count does not determine the indicator at a
specific legal reader bank. Copy support and 1/83 background is the primary
requested approximation; the all-same-input extension remains diagnostic.
"""
from common import *

def predict(features,variant='primary'):
    mass=early=last=0.;aligned=0;opportunities=0
    for z in features:
        # Explicitly allowlist the five covariates. No relation/equality flag,
        # recorded S2, ciphertext, key, E8 or b can affect the forecast.
        F=z['fixed'];copied=z['copy']=='copied_aligned';lag=z['lag']
        if variant=='primary':p=F/83 if copied else 1/83
        elif variant=='same_input':p=F/83 if z['same_letter'] else (83-F)/(83*82)
        else:raise ValueError(variant)
        mass+=p;early+=p*(lag<=8);last+=p*(lag>=29)
        aligned+=copied;opportunities+=1
    return dict(S2=mass,E8=early/mass if mass else None,last_eighth_expected=last,
                opportunities=opportunities,copied_aligned_opportunities=aligned)

def forecasts_only(z):
    f=[{k:r[k] for k in ['fixed','copy','lag','same_letter']} for r in z['eligible']]
    return dict(id=z['id'],trial=z['trial'],control=z['control'],source_level=z['source_level'],
                mechanism=z['mechanism'],primary=predict(f),same_input=predict(f,'same_input'))

def count_only_counterexample():
    # Both permutations have two disturbed sites, but a read at0 is fixed only
    # by the first. Thus identical lengths/support trajectories can give
    # return probability1 versus0 under a deterministic reader.
    a=[0,1,2,3,5,4,6];b=[1,0,2,3,4,5,6]
    assert sum(i!=x for i,x in enumerate(a))==sum(i!=x for i,x in enumerate(b))==2
    assert a[0]==0 and b[0]!=0
    return dict(n=7,read_site=0,delta_a=a,delta_b=b,disturbed_a=2,disturbed_b=2,
                returns=[True,False],conclusion='Support count alone is not an exact deterministic predictive statistic; a uniform-reader or fitted orientation law is an extra assumption.')

def freeze():
    initialize();clock('Stage3 before S0-only law freeze; S1/null outcomes not aggregated')
    assert json.loads((OUT/'STAGE1_VALIDATION.json').read_text())['status']=='PASS'
    s0=[]
    with (GEN/'attributions.jsonl').open() as f:
        for line in f:
            z=json.loads(line)
            if not z['control'] and z['source_level']=='S0':s0.append(z)
    assert len(s0)==96
    training={}
    for arm in ARMS:
        zz=[z for z in s0 if z['mechanism']==arm]
        training[arm]={v:dist([forecasts_only(z)[v]['S2'] for z in zz]) for v in ['primary','same_input']}
        training[arm]['observed']=dist([z['S2'] for z in zz])
    z=dict(status='FROZEN',utc=dt.datetime.now(dt.timezone.utc).isoformat(),training_packets=96,
           adjustable_parameters=0,background_probability=1/83,law_code=pin(OUT/'law.py'),
           protocol_sha256=sha((OUT/'PROTOCOL.json').read_bytes()),training_diagnostics=training,
           no_model_selection_from_S1_or_nulls=True,counterexample=count_only_counterexample(),
           primary_success_rule=json.loads((OUT/'PROTOCOL.json').read_text())['stage3']['success'],
           exact_algebra='Delta prime=U_i inverse Delta U_j. Under common U it is conjugated, preserving F, though which read sites are fixed can change.',
           E8_limitation='Ratio of expected first-eight returns to expected S2; not an exact expected random ratio under dependent span outcomes.')
    save('LAW_FREEZE.json',z)
    (OUT/'LAW_FREEZE.sha256').write_text(sha((OUT/'LAW_FREEZE.json').read_bytes())+'  LAW_FREEZE.json\n')
    print(json.dumps(training),flush=True)
    clock('Stage3 S0-only law frozen checkpoint')

def seal_predictions():
    initialize();clock('Stage3 before held-out conditional prediction seal')
    fr=json.loads((OUT/'LAW_FREEZE.json').read_text());assert fr['law_code']==pin(OUT/'law.py')
    out=[]
    for line in (GEN/'attributions.jsonl').open():out.append(forecasts_only(json.loads(line)))
    with (GEN/'forecasts.jsonl').open('w') as f:
        for z in out:f.write(json.dumps(z)+'\n')
    cells={}
    for source in ['S0','S1']:
        for control in [False,True]:
            for arm in ARMS:
                zz=[z for z in out if z['source_level']==source and z['control']==control and z['mechanism']==arm]
                name=arm+'-'+source+('-null' if control else '')
                cells[name]={v:{k:dist([z[v][k] for z in zz]) for k in ['S2','E8','last_eighth_expected']} for v in ['primary','same_input']}
    save('PREDICTIONS_BEFORE_EVALUATION.json',dict(status='SEALED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),
         law_freeze_sha256=sha((OUT/'LAW_FREEZE.json').read_bytes()),packet_predictions=pin(GEN/'forecasts.jsonl'),cells=cells,
         scope='Conditional forecasts on saved keys/texts; no technical blinding and no new draws. Forecast program excludes all recorded outcome fields.'))
    (OUT/'PREDICTIONS_BEFORE_EVALUATION.sha256').write_text(sha((OUT/'PREDICTIONS_BEFORE_EVALUATION.json').read_bytes())+'  PREDICTIONS_BEFORE_EVALUATION.json\n')
    save('PREDICTIONS_BEFORE_DRAWS.json',dict(status='NO_FRESH_DRAWS',saved_packet_predictions='PREDICTIONS_BEFORE_EVALUATION.json',
         causal_stage='Pending binding Stage3 evaluation; no fresh Stage4 draws unless passed.',
         b_prediction='The support-count S2 law has no independent b prediction; b needs the full unequal-clock collision kernel. Do not invent b medians from it.'))
    clock('Stage3 held-out predictions sealed checkpoint')

if __name__=='__main__':
    if sys.argv[1]=='freeze':freeze()
    elif sys.argv[1]=='predict':seal_predictions()
    else:raise ValueError(sys.argv[1])
