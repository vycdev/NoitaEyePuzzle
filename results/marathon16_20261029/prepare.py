"""Saved-only replay, coupled .05 effect capability, complete receipt rehearsal."""
from common import *
import stats,physical,run,delivery,random,copy,csv,itertools
SAVED=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated')
def authenticate(p):
    manifest=json.loads((ROOT/'results/tc_late_onset_20261029/GENERATED_MANIFEST.json').read_text());got=pin(p);want=next(x for x in manifest['files'] if Path(x['path']).name==p.name)
    assert all(got[k]==want[k] for k in ['sha256','bytes']);return got

def fixtures():
    for n in [0,1,3,4,7,8,13,64,65]:
        a=[0,1]+list(range(2,2+n));b=[0,99]+list(range(2,2+n));z=stats.recount([a,b]);assert z['Lmax']==min(n,64)
        assert stats.independent_runs([a,b])=={k:z[k] for k in stats.independent_runs([a,b])}
    assert stats.paired_shift([.05]*32)['p']==2**-32
    assert stats.paired_shift([-.05]*32)['p']==1
    assert stats.paired_shift([0.,None])['p']==1
    assert stats.holm([.001,.03,.004])==[.003,.03,.008]
    assert stats.marginals([0]*5,[4,4,8,16,32])==dict.fromkeys(MARGINAL_NAMES)
    assert stats.marginals([1,2,3,0,0],[4,4,8,16,32])['R_early_over_R_flat']==math.inf
    x=dict(b=110.904,S2=66,C6=32.5091324,E8=.227);assert stats.predicates(x)['onset_corner'];assert not stats.predicates({**x,'C6':32.5091323})['onset_corner'];assert not stats.predicates({**x,'E8':15/66})['onset_corner'];assert stats.predicates({**x,'E8':15/66})['onset_exact']
    assert json.loads(json.dumps(clean([None,math.inf,-math.inf])))==[None,'+inf','-inf']
    return dict(lag_boundaries=9,exact_paired_sign_and_Holm=True,missing_infinity=True,onset_C6_boundaries=True)

def power(saved):
    from scipy.stats import beta
    # Persist resolution BEFORE the first numerical effect draw.
    floor=dict(n=32,raw_floor=2**-32,Holm3_floor=3*2**-32,formula='2^-nonzero pairs; three nonzero arms at equal minimum give3*2^-32',attainability='32 same-direction nonzero pairs',status='PASS; can attain Holm3<.01')
    save('POWER_FLOOR.json',floor)
    source=[stats.recount(q['S']) for q in saved];source=[q for q in source if q['E8'] is not None and q['E8']>=.05];assert len(source)>=32
    import numpy as np
    r=np.random.default_rng(214900000);B=1024;hits={a:0 for a in ARMS};shifts={a:[] for a in ARMS};realized=[]
    for rep in range(B):
        ts=[]
        for j,a in enumerate(ARMS):
            d=[]
            for i in range(32):
                s=source[(i+rep*32+j*7)%len(source)];N=s['S2'];p=s['E8'];u=r.random(N)
                ref=int((u<p).sum());treated=int((u<p-.05).sum());d.append((ref-treated)/N)
            test=stats.paired_shift(d);ts.append(test['p']);shifts[a].append(test['mean_difference'])
        for a,p in zip(ARMS,stats.holm(ts)):hits[a]+=p<.01
    result={a:dict(simulations=B,detections=hits[a],estimated_power=hits[a]/B,lower95=float(beta.ppf(.05,hits[a],B-hits[a]+1)) if hits[a] else 0,mean_realized_shift=statistics.mean(shifts[a]),planted_expected_shift=.05,n=32,seed=214900000,noise='Saved TB3 E8/S2 parameter pairs; common-uniform binomial thinning p to p-.05 at fixed S2; same source realization remains paired. Numerical statistic control, not a physically regenerated cipher.',scope='Power only for this monotone highly coupled alternative; does not assert power for arbitrary mechanism noise, independent returns, or Eye inference.',pass_rule='one-sided95% exact binomial lower bound>=.80') for a in ARMS}
    for z in result.values():z['pass']=z['lower95']>=.8
    return result

def bracket(seed,n=128):
    arr=[]
    for j in range(n):
        s=copy.deepcopy(seed);low=j<max(2,n//16)
        s.update({k:v+(-1 if low else 1)*max(.001,abs(v)*.01) for k,v in SCALAR_EYE.items()})
        s.update(S2=65 if low else (67 if j<n//8 else 66),E8=.226 if low or j>=n//8 else .229,C6=33,doubles=0,hits={k:True for k in THRESHOLDS},joint=True)
        s.update({k:v+(-.00001 if low else .00001) for k,v in zip(MARGINAL_NAMES,MARGINAL_EYE)});s.update(stats.predicates(s));arr.append(s)
    return arr

def rehearse(saved_scores,packets,power_result,pre):
    ss=[stats.score(q) for q in packets];(GEN/'fixture_scores.jsonl').write_text(''.join(json.dumps(clean(s))+'\n' for s in ss))
    run.analysis(ss,ARMS+['TB3']);stats.paired(ss);stats.paired(ss,control=True)
    zero={a:{**power_result[a],'pass':False} for a in ARMS};assert run.decide_pilot([],zero)['status'].startswith('NOT_RUN')
    actual=run.decide_pilot(ss,power_result);assert run.decide_main([],[])['reading']=='NONE'
    passed=[]
    for positive in [False,True]:
        # Saved score payloads with declared boundary perturbations; these are
        # renderer/routing fixtures, not new independent source/key samples.
        z=stats.strata(bracket(ss[0]));assert z['card_v3'] and z['provisional_cohort_v5'] and stats.reading(z)=='CANDIDATE'
        bad=stats.strata([{**s,'F_early':.99} for s in bracket(ss[0])]);assert bad['current_card_primary'] and not bad['provisional_cohort_v5'] and stats.reading(bad)=='NONE'
        cells={a:copy.deepcopy(z if positive else bad) for a in ARMS+['TB3']}
        original_analysis=run.analysis;original_paired=stats.paired
        def fakeanalysis(rows,arms):return ({a:cells[a] for a in arms},{a:cells[a] for a in arms})
        def faketests(rows,arms=ARMS,control=False):
            return {a:{**stats.paired_shift([.05]*32 if positive else [-.05]*32),'p':2**-32 if positive else 1.,'Holm_p':3*2**-32 if positive else 1.} for a in arms}
        run.analysis=fakeanalysis;stats.paired=faketests
        try:
            p=run.decide_pilot(ss,power_result);assert p['selected']==(ARMS if positive else [])
            m=run.decide_main(ss,p['selected']);assert m['reading']==('CANDIDATE' if positive else 'NONE')
        finally:run.analysis=original_analysis;stats.paired=original_paired
        for stage,result in [('pilot',p),('main',m)]:
            (GEN/f'rehearsal_{positive}_{stage}.json').write_text(json.dumps(clean(result),indent=2)+'\n')
        report=delivery.report(p,m,dict(status='REHEARSAL',packets=0),dict(frozen_utc='REHEARSAL ONLY',sha256='REHEARSAL'),pre,power_result,read('CATALOG.json'),read('LEDGER_FOLD.json'))
        (GEN/f'rehearsal_{positive}.md').write_text(report);assert len(report)>5000
        text=delivery.export_scores(ss);(GEN/f'rehearsal_{positive}.csv').write_text(text);assert len(list(csv.DictReader(io_string(text))))==len(ss)
        # Production finalizer, with only input/pin/output boundaries redirected.
        dry=GEN/f'finalizer_{positive}';dry.mkdir();(dry/'notes').mkdir();dryout=dry/'results';dryout.mkdir();drygen=dryout/'generated';drygen.mkdir()
        values={'PILOT.json':p,'MAIN.json':m,'VALIDATION.json':dict(status='REHEARSAL',packets=0),'PRECHECK.json':pre,'POWER.json':power_result,'CATALOG.json':read('CATALOG.json'),'LEDGER_FOLD.json':read('LEDGER_FOLD.json')}
        originals={k:getattr(run,k) for k in ['verify','ROOT','OUT','GEN','read','save','clock']}
        (dryout/'protocol.sha256').write_text('REHEARSAL\n')
        run.verify=lambda:dict(frozen_utc='REHEARSAL ONLY');run.ROOT=dry;run.OUT=dryout;run.GEN=drygen;run.read=lambda n:values[n];run.save=lambda n,v:(dryout/n).write_text(json.dumps(clean(v),indent=2)+'\n');run.clock=lambda s:None
        try:run.finalize();assert (dry/'notes/MARATHON16_20261029.md').exists();assert (dryout/'CHECKS.json').exists();assert (dryout/'GENERATED_MANIFEST.json').exists()
        finally:
            for k,v in originals.items():setattr(run,k,v)
        passed.append(dict(positive=positive,production_decision_and_finalizer=True,saved_data_payload=True,explicit_boundary_perturbations=True,scientific_credit=0))
    cc=card().score(packets[0])[0]
    for status in ['EXACT','AT_LEAST','UNKNOWN']:
        c={**cc,'closure_status':status}
        if status=='UNKNOWN':c.update(closures=0,hits={**c['hits'],'closures':None},joint=None)
        card().summarize([c]*32)
    return dict(status='PASS',branches=passed,power_stop=True,actual_saved_analysis=True,CSV_JSON_report_manifest=True,v3_v5_and_marginal_veto=True,closure_statuses=['EXACT','AT_LEAST','UNKNOWN'],missing_infinity=True,positive_fixtures_are_not_evidence=True)
def io_string(t):
    import io
    return io.StringIO(t)

def main():
    clock('Stage3 before saved replay and all analysis/finalizer branches')
    auth=[authenticate(SAVED/f'confirm_{t}.jsonl') for t in ['packets','scores']]
    qs=[q for q in rows(SAVED/'confirm_packets.jsonl') if q['id']=='TB3'];ref={q['trial']:q for q in rows(SAVED/'confirm_scores.jsonl') if q['id']=='TB3'};assert len(qs)==256
    selected=qs[:8];replayed=node('replay',[{k:q[k] for k in ['id','trial','m','level','c','stage']} for q in selected],'saved_replay',600);assert replayed==selected
    historical=[]
    for q in qs:
        z=stats.recount(q['S']);h=ref[q['trial']];assert z['S2']==h['S2']==q['values']['S2'];assert z['lag_counts']==h['lag_counts'] and z['opportunities']==h['opportunities'];historical.append({**h,**z})
    assert sum(stats.predicates(z)['onset_corner'] for z in historical)==19
    for q in selected:
        h=ref[q['trial']];s=card().score(q)[0]
        for k,v in s.items():assert (isinstance(v,float) and abs(v-h[k])<1e-9) or v==h[k],(k,v,h[k])
        m=physical.Machine(q['key'])
        for c,p in zip(q['S'],q['pt']):assert m.codec(c)[0]==p
    seeds=[next(q for q in qs if q['language']==l) for l in ['en','fi']]
    jobs=[dict(base=q,job=dict(id=a,trial=q['trial'],control=c,stage='saved-source-fixture')) for q in seeds for a in ARMS+['TB3'] for c in [False,True]]
    packets=node('fixture',jobs,'saved_mechanisms',1200);oldv=load('independent214',ROOT/'results/marathon14_20261029/independent.py');witnesses=[]
    for q in packets:
        m=physical.Machine(q['key'])
        for c,p in zip(q['S'],q['pt']):assert m.codec(c)[0]==p
        s=stats.score(q);v=oldv.measure(q,OPEN)
        assert all((x is None and s[k] is None) or abs(x-s[k])<1e-9 for k,x in v.items());witnesses.append(physical.block_witnesses(q))
    pre=dict(status='PASS',saved_packets=8,saved_full256_lag_recounts=256,historical_TB3_onsets=19,authenticated=auth,saved_source_mechanism_packets=len(packets),all_independent_PRF_physical_decodes=True,all_independent_scalars=True,block_witnesses=witnesses,fixtures=fixtures(),tiny=read('TINY.json'),hand=read('HAND.json'))
    pp=power(qs);save('POWER.json',pp);assert all(z['pass'] for z in pp.values()),'capability stop'
    rehearsal=rehearse(historical,packets,pp,pre);save('REHEARSAL.json',rehearsal);save('PRECHECK.json',pre)
    clock('Stage3 saved replay/power/full rehearsal PASS checkpoint')
if __name__=='__main__':main()
