from common import *
import stats,physical,delivery,random,itertools
def authenticate(p,manifest):
    got=pin(p);want=next(x for x in manifest['files'] if Path(x['path']).name==p.name)
    assert all(got[k]==want[k] for k in ['sha256','bytes']);return got
def fixtures():
    # Lag boundaries, clips, missing/infinity and sign-flip/aggregation paths.
    checks=[]
    for n in [0,1,3,4,7,8,13,64,65]:
        a=[0,1]+list(range(2,2+n));b=[0,99]+list(range(2,2+n))
        z=stats.recount([a,b]);assert z['Lmax']==min(n,64) and z['N4']==int(n>=4) and z['N8']==int(n>=8);assert stats.independent_runs([a,b])=={k:z[k] for k in stats.independent_runs([a,b])};checks.append(n)
    for S in [[[1,2],[1,2]],[[1,2],[9,2]],[[1,2],[1,9]]]:assert stats.recount(S)['S2']==0
    for size in range(8):
        d=[(i%5)-2 for i in range(size)];z=stats.exact_signflip(d);allv=[sum(x*y for x,y in zip(d,s)) for s in itertools.product([-1,1],repeat=size)];assert z['p']==sum(x>=sum(d) for x in allv)/len(allv)
    assert stats.holm([.001,.03,.004])==[.003,.03,.008]
    assert stats.marginals([0]*5,[4,4,8,16,32])==dict.fromkeys(MARGINAL_NAMES)
    assert stats.marginals([1,2,3,0,0],[4,4,8,16,32])['R_early_over_R_flat']==math.inf
    x=dict(b=110.904,S2=66,C6=32.5091324,E8=.227);assert stats.predicates(x)['onset_corner'];assert not stats.predicates({**x,'C6':32.5091323})['onset_corner'];assert stats.predicates({**x,'E8':15/66})['onset_exact'] and not stats.predicates({**x,'E8':15/66})['onset_corner']
    assert json.loads(json.dumps(clean([None,math.inf,-math.inf])))==[None,'+inf','-inf']
    return dict(lag_run_lengths=checks,zero_prefix_identical_and_no_opportunity=True,exact_signflip_bruteforce=8,missing_infinity=True,Holm_order=True,onset_C6_boundaries=True)
def power(saved):
    from scipy.stats import beta
    vals=[stats.recount(q['S'])['Lmax'] for q in saved];r=random.Random(199900000);B=1024;hits=dict.fromkeys(ARMS,0)
    for _ in range(B):
        ts=[]
        for a in ARMS:
            d=[min(64,r.choice(vals)+2)-r.choice(vals) for _ in range(32)];ts.append(stats.exact_signflip(d)['p'])
        for a,p in zip(ARMS,stats.holm(ts)):hits[a]+=p<.01
    out={a:dict(simulations=B,detections=hits[a],estimated_power=hits[a]/B,lower95=float(beta.ppf(.05,hits[a],B-hits[a]+1)) if hits[a] else 0.,planted_shift=2,n=32,seed=199900000,noise='two independent empirical saved TB3 Lmax draws per pair; add2 to treated and clip64',pass_rule='one-sided95% exact binomial lower bound>=.8') for a in ARMS}
    for z in out.values():z['pass']=z['lower95']>=.8
    return out
def main():
    clock('Stage2 before saved replay, hand traces, full rehearsal')
    f=ROOT/'results/tc_late_onset_20261029';manifest=json.loads((f/'GENERATED_MANIFEST.json').read_text());auth=[authenticate(f/'generated'/('confirm_'+t+'.jsonl'),manifest) for t in ['packets','scores']]
    qs=[q for q in rows(f/'generated/confirm_packets.jsonl') if q['id']=='TB3'];ref={q['trial']:q for q in rows(f/'generated/confirm_scores.jsonl') if q['id']=='TB3'};assert len(qs)==256
    selected=qs[:8];jobs=[{k:q[k] for k in ['id','trial','m','level','c','stage']} for q in selected];replayed=node('replay',jobs,'saved_replay',600);assert replayed==selected
    C=card();oldv=load('validation199',ROOT/'results/marathon14_20261029/independent.py');count155=load('counter155',ROOT/'results/lag_shape_redteam_20261029/counter.py')
    counters=fixtures();savedchecks=[];saved_scores=[]
    for q in qs:
        o=stats.recount(q['S']);hist=ref[q['trial']]
        assert o['S2']==hist['S2']==q['values']['S2'];assert o['lag_counts']==hist['lag_counts'] and o['opportunities']==hist['opportunities'];assert o['run13']==False
        m=count155.stats(o['bins'],o['bin_opportunities']);assert all((x is None and y is None) or x==y or abs(x-y)<1e-12 for x,y in zip(m,[o[k] for k in MARGINAL_NAMES]))
        for drop in [False,True]:
            z=stats.recount(q['S'],drop);assert stats.independent_runs(q['S'],drop)=={k:z[k] for k in stats.independent_runs(q['S'],drop)}
        s={**hist,**o};s.update(stats.predicates(s));saved_scores.append(s)
    assert sum(s['onset_corner'] for s in saved_scores)==19
    for q in selected:
        hist=ref[q['trial']];s=C.score(q)[0]
        for k,v in s.items():
            if isinstance(v,float):assert abs(v-hist[k])<1e-9,(k,v,hist[k])
            else:assert v==hist[k],(k,v,hist[k])
        assert physical.physical(q['key'],q['S'][0])[0]==q['pt'][0]
        for b,p in zip(q['S'],q['pt']):assert physical.physical(q['key'],b)[0]==p
        savedchecks.append(dict(trial=q['trial'],full_packet_replay=True,all_card_fields=True,physical_decode=True))
    hand=node('hand',[{}],'hand',300);assert len(hand)==3
    for h in hand:
        physical.legal(h['key']);pt,states=physical.physical(h['key'],h['output'],trace=True);assert pt==h['input'] and states==h['states'];out,states=physical.physical(h['key'],h['input'],False,True);assert out==h['output'] and states==h['states']
    # Two previously saved sources spanning EN/FI, each new fixed key + null.
    seeds=[next(q for q in qs if q['language']==l) for l in ['en','fi']]
    fixture_jobs=[dict(base=q,job=dict(id=a,trial=q['trial'],control=c,stage='saved-source-fixture')) for q in seeds for a in ARMS+['TB3'] for c in [False,True]]
    fixture_packets=node('fixture',fixture_jobs,'saved_mechanisms',1200);fixture_scores=[];witnesses=[]
    for q in fixture_packets:
        physical.legal(q['key'])
        for p,b in zip(q['pt'],q['S']):assert physical.physical(q['key'],b)[0]==p
        witnesses.append(physical.block_witnesses(q));s=stats.score(q);fixture_scores.append(s)
        values=oldv.measure(q,OPEN)
        assert all((v is None and s[k] is None) or abs(v-s[k])<1e-9 for k,v in values.items())
    cells={a:stats.strata([s for s in fixture_scores if s['id']==a and not s['control']]) for a in ARMS};tests=stats.paired(fixture_scores);nulltests=stats.paired(fixture_scores,control=True)
    pp=power(qs);save('POWER.json',pp)
    assert all(z['pass'] for z in pp.values()),'power stop is supported by controller; see POWER.json'
    # Rehearse both selector branches and all summary conjunctions with saved scores.
    fakecells={a:{**z,'structure_pass':True,'card':{**z['card'],'doubles':0}} for a,z in cells.items()}
    faketests={a:{'Holm_p':.001,'mean_difference':2} for a in ARMS}
    assert stats.pilot_decision(fakecells,faketests,pp)==ARMS
    assert stats.pilot_decision(fakecells,{a:{'Holm_p':1.,'mean_difference':0} for a in ARMS},pp)==[]
    assert stats.pilot_decision(fakecells,faketests,{a:{'pass':False} for a in ARMS})==[]
    for label in ['LEAD','WEAK','NONE']:
        z=dict(provisional_cohort_v5=label=='LEAD',structure_pass=label!='NONE',counts={'onset_corner':3 if label=='LEAD' else 1},runs64={'full':{'run13':int(label=='LEAD')}});assert stats.reading(z)==label
    # Real aggregate input brackets every scalar and target. Then one marginal flip.
    bracket=[]
    for low in [True,False]:
        for _ in range(16):
            s=fixture_scores[0].copy();s.update({k:v+(-1 if low else 1)*max(.001,abs(v)*.01) for k,v in SCALAR_EYE.items()});s.update(S2=65 if low else 67,E8=.226 if low else .229,doubles=0,hits={k:True for k in THRESHOLDS},joint=True)
            s.update({k:v+(-.00001 if low else .00001) for k,v in zip(MARGINAL_NAMES,MARGINAL_EYE)});bracket.append(s)
    assert stats.cell(bracket)['provisional_cohort_v5']
    bad=[{**s,'F_early':.99} for s in bracket];assert stats.cell(bad)['current_card_primary'] and not stats.cell(bad)['provisional_cohort_v5']
    cc=C.score(seeds[0])[0];assert cc['closure_status'] in ['AT_LEAST','EXACT'];unknown={**cc,'closures':0,'closure_status':'UNKNOWN','hits':{**cc['hits'],'closures':None},'joint':None};assert not C.summarize([unknown]*32)['pass'];exact={**cc,'closure_status':'EXACT'};C.summarize([exact]*32)
    pilot=dict(status='REHEARSAL',cells=cells,paired_tests=tests,key_shuffled_tests=nulltests,selected=[])
    pre=dict(status='PASS',saved_packets=8,saved_scores_recounted=256,historical_onsets=19,all256_run13=0,saved_checks=savedchecks,hand_fixtures=[dict(id=h['id'],ticks=len(h['input']),states_exact=True) for h in hand],saved_source_mechanism_packets=len(fixture_packets),block_witnesses=witnesses,fixtures=counters,branches=['pass/fail power','pass/fail pilot','screen/not-run','LEAD/WEAK/NONE','v3/v5 conjunction and marginal veto','C6 onset veto','missing/infinity/JSON','UNKNOWN/EXACT/AT_LEAST closures','CSV/export','report','manifest','paired control'],authenticated=auth)
    save('PRECHECK.json',pre)
    mock_protocol={'frozen_utc':'REHEARSAL ONLY'}
    # Report obtains a hash from file: use a separate temporary pre-seal marker,
    # remove it after exercising the renderer. It is not a protocol seal.
    (OUT/'protocol.sha256').write_text('REHEARSAL-ONLY\n')
    for positive in [False,True]:
        sc=dict(status='REHEARSAL screen' if positive else 'NOT_RUN binding pilot stop',reading='WEAK' if positive else 'NONE',cells={a:{**z,'reading':'WEAK'} for a,z in cells.items()} if positive else {},next='fixture only')
        rendered=delivery.report(pilot,sc,{'status':'REHEARSAL'},mock_protocol,pre,pp)
        (GEN/('rehearsal_'+str(positive)+'.md')).write_text(rendered);assert len(rendered)>1000
    (OUT/'protocol.sha256').unlink()
    (GEN/'rehearsal_cases.csv').write_text(delivery.export_scores(fixture_scores));assert len(list(__import__('csv').DictReader((GEN/'rehearsal_cases.csv').open())))==len(fixture_scores)
    save('REHEARSAL.json',clean(dict(status='PASS',cells=cells,tests=tests,null_tests=nulltests,manifest=[pin(GEN/'rehearsal_cases.csv')],no_fresh_natural_sources=True)))
    clock('Stage2 saved replay, hand, complete analysis/receipt rehearsal PASS checkpoint')
if __name__=='__main__':main()
