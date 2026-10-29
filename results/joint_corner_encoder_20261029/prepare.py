"""Saved214 rehearsals only; no namespace229 fresh pilot before seal."""
from common import *
import analysis,stats,physical,delivery,copy,csv,io
SAVED=ROOT/'results/marathon16_20261029/generated'

def authenticate(p,manifest):
    got=pin(p);want=next(x for x in json.loads(manifest.read_text())['files'] if Path(x['path']).name==p.name);assert all(got[k]==want[k] for k in ['bytes','sha256']);return got

def bracket(seed,n=32):
    out=[]
    for j in range(n):
        s=copy.deepcopy(seed);low=j<max(2,n//16)
        s.update({k:v+(-1 if low else 1)*max(.001,abs(v)*.01) for k,v in SCALAR_EYE.items()});s.update(S2=65 if low else 67,E8=.226 if low else .229,C6=33,doubles=0,hits={k:True for k in THRESHOLDS},joint=True)
        s.update({k:v+(-.00001 if low else .00001) for k,v in zip(MARGINAL_NAMES,MARGINAL_EYE)});s.update(stats.predicates(s));out.append(s)
    return out

def rehearse(ss):
    actual=analysis.pilot(ss);assert len(actual['cells'])==6
    cc={a:analysis.cell(bracket(ss[0])) for a in CELLS}
    # True ties resolve catalog order; E8 tie and onset tie cases are explicit.
    assert analysis.selection(cc)['selected']=='TB3-S0'
    cc['GX-S1']['counts']['onset_corner']+=1;assert analysis.selection(cc)['selected']=='GX-S1'
    cc['GX-S1']['counts']['onset_corner']-=1;cc['DP2-S0']['E8']['median']=.227;assert analysis.selection(cc)['selected']=='DP2-S0'
    for a in CELLS:cc[a]['S2']['inside']=False
    stop=analysis.selection(cc);assert stop['selected'] is None
    pstop={**actual,**stop};assert analysis.route(pstop)['stop']=='PILOT ELIGIBILITY STOP'
    # Boundary fixtures exercise each individual eligibility rejection.
    good=analysis.cell(bracket(ss[0]));rejections=[]
    for name in [*THRESHOLDS,'doubles','S2']:
        z=copy.deepcopy(good)
        if name in THRESHOLDS:z['card']['structure'][name]['hits']=[3,3]
        elif name=='doubles':z['card']['doubles']=1
        else:z['S2']['inside']=False
        assert analysis.selection({'TB3-S0':z})['selected'] is None;rejections.append(name)
    assert analysis.mcnemar_table([0,0,7,0])['p']==2**-7
    assert analysis.mcnemar_table([0,0,6,0])['p']==2**-6
    assert analysis.mcnemar_table([32,0,0,0])['p']==1
    assert analysis.mcnemar_table([0,2,5,0])['p']==29/128
    assert analysis.mcnemar_table([0,5,2,0])['p']==120/128
    capgood=analysis.power_from_table([16,0,16,0]);capbad=analysis.power_from_table([32,0,0,0]);assert capgood['pass_capability'] and not capbad['pass_capability']
    assert analysis.needed_n([32,0,0,0])['n'] is None
    assert analysis.needed_n([16,0,16,0])['n']==128
    assert analysis.route({**actual,'selected':'DP2-S0'},capbad)['stop']=='CAPABILITY STOP'
    assert analysis.route({**actual,'selected':'DP2-S0'},capgood)['main_status']=='AUTHORIZED'
    # Actual paired outcomes from saved data pass through production aggregation.
    actual_test=analysis.mcnemar_pairs(ss,'DP2-S0');assert actual_test['n']==2
    # Reuse saved payload with declared boundary perturbations for all finalizers.
    passed=[]
    for label in ['PILOT STOP','POWER STOP','NONE','SHIFT ONLY','JOINT-CORNER ENCODER','NONE SIGNIFICANT BELOW20','V5 VETO']:
        good128=analysis.cell(bracket(ss[0],128));good128['counts']['onset_corner']=24
        cc={'TB3-S0':copy.deepcopy(good128),'DP2-S0':copy.deepcopy(good128)}
        if label=='SHIFT ONLY':cc['DP2-S0']['card_v3']=False
        if label=='V5 VETO':cc['DP2-S0']['provisional_cohort_v5']=False
        if label=='NONE SIGNIFICANT BELOW20':cc['DP2-S0']['counts']['onset_corner']=19
        t=analysis.mcnemar_table([96,0,32,0] if label!='NONE' else [128,0,0,0]);expected='NONE' if label in ['NONE','NONE SIGNIFICANT BELOW20'] else 'SHIFT ONLY' if label=='SHIFT ONLY' else 'JOINT-CORNER ENCODER'
        m=dict(status='COMPLETE',selected='DP2-S0',cells=cc,controls=cc,mcnemar=t,control_mcnemar=t,verdict=analysis.verdict(t,cc,'DP2-S0'))
        if label not in ['PILOT STOP','POWER STOP']:assert m['verdict']==expected
        p=actual if label!='PILOT STOP' else pstop;p={**p,'selected':None if label=='PILOT STOP' else 'DP2-S0'}
        c=dict(status='NOT_RUN binding pilot eligibility stop',pass_capability=False) if label=='PILOT STOP' else dict(status='COMPLETE',**(capbad if label=='POWER STOP' else capgood))
        if label in ['PILOT STOP','POWER STOP']:m=dict(status=analysis.route(p,c)['main_status'],cells={},controls={},verdict='NONE')
        d=analysis.route(p,c,m);dry=GEN/('finalizer_'+label.replace(' ','_'));(dry/'notes').mkdir(parents=True);o=dry/'results';(o/'generated').mkdir(parents=True)
        delivery.finalize(o,dry,p,c,m,dict(status='REHEARSAL',packets=0), 'REHEARSAL ONLY',d,ss)
        text=(dry/'notes/JOINT_CORNER_ENCODER_20261029.md').read_text();assert len(text)>2000;assert len(list(csv.DictReader(io.StringIO((o/'CASES.csv').read_text()))))==len(ss)
        assert (o/'GENERATED_MANIFEST.json').exists() and (o/'CHECKS.json').exists();passed.append(dict(branch=label,production_finalizer=True,scientific_credit=0))
    assert stats.marginals([0]*5,[4,4,8,16,32])==dict.fromkeys(MARGINAL_NAMES)
    assert stats.marginals([1,2,3,0,0],[4,4,8,16,32])['R_early_over_R_flat']==math.inf
    x=dict(b=110.904,S2=66,C6=32.5091324,E8=.227);assert stats.predicates(x)['onset_corner'];assert not stats.predicates({**x,'E8':15/66})['onset_corner'];assert stats.predicates({**x,'E8':15/66})['onset_exact']
    for status in ['EXACT','AT_LEAST','UNKNOWN']:
        z={**ss[0],'closure_status':status}
        if status=='UNKNOWN':z.update(closures=0,hits={**z['hits'],'closures':None},joint=None)
        card().summarize([z]*32)
    return dict(status='PASS',saved_analysis=True,selection_ties_and_catalog=True,all_eligibility_rejections=rejections,exact_McNemar_boundary_7_vs6=True,capability_bootstrap_B2000_positive_negative=True,needed_n_branches=True,branches=passed,missing_infinity_onset_boundaries=True,closure_statuses=['EXACT','AT_LEAST','UNKNOWN'],positive_fixtures_not_evidence=True)

def main():
    clock('Stage1 before saved-only rehearsal and independent precheck')
    auth=[authenticate(SAVED/f'pilot_{k}.jsonl',ROOT/'results/marathon16_20261029/GENERATED_MANIFEST.json') for k in ['packets','scores']]
    lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl');auth.append(authenticate(lane,ROOT/'results/tc_late_onset_20261029/GENERATED_MANIFEST.json'))
    oldqs=rows(SAVED/'pilot_packets.jsonl');tt=[next(q['trial'] for q in oldqs if q['language']==l) for l in ['en','fi']]
    jobs=[dict(id=a,mechanism=a.split('-')[0],source_level=a.split('-')[1],trial=t,control=c,stage='saved214-fixture') for t in tt for a in CELLS for c in [False,True]]
    qq=node('draw',jobs,'saved214',900);ss=[analysis.score(q) for q in qq];matching=0
    for q in qq:
        if q['source_level']=='S0' and q['mechanism'] in ['DP2','TB3']:
            old=next(z for z in oldqs if z['id']==q['mechanism'] and z['trial']==q['trial'] and z['control']==q['control']);assert q['S']==old['S'] and q['source_hash']==old['source_hash'];matching+=1
        m=physical.Machine(q['key'])
        for ct,pt in zip(q['S'],q['pt']):assert m.codec(ct)[0]==pt;assert m.codec(pt,False)[0]==ct
        physical.block_witnesses(q)
    # Independently replay saved121 generator, without reading new229 namespace.
    q121=[q for q in rows(lane) if q['id']=='TB3'][:2];replay=node('replay121',[{k:q[k] for k in ['id','trial','m','level','c','stage']} for q in q121],'saved121',600);assert replay==q121
    old=load('preindependent229',ROOT/'results/marathon14_20261029/independent.py');counter=load('prelag229',ROOT/'results/lag_shape_redteam_20261029/counter.py')
    for q,s in zip(qq,ss):
        for k,v in old.measure(q,OPEN).items():assert (v is None and s[k] is None) or abs(v-s[k])<1e-9,(k,v,s[k])
        cc,oo=counter.pool(counter.count_packet(q['S']));vv=counter.stats(cc,oo)
        for k,v in zip(MARGINAL_NAMES,vv):assert (v is None and s[k] is None) or v==s[k] or abs(v-s[k])<1e-12
    # Both source levels share base keys, and all mechanisms share source within level.
    for t in tt:
        g=[q for q in qq if q['trial']==t];assert len({q['base_key_hash'] for q in g})==1
        for source in ['S0','S1']:assert len({q['source_hash'] for q in g if q['source_level']==source})==1
    save('PRECHECK.json',dict(status='PASS',authenticated=auth,saved214_exact_mechanism_null_replays=matching,saved121_exact_packet_replays=2,independent_physical_packets=len(qq),independent_scalar_packets=len(qq),independent155_packets=len(qq),tiny=read('TINY.json'),no_fresh229_draws=True))
    save('REHEARSAL.json',rehearse(ss));clock('Stage1 saved analysis/branches/independent precheck checkpoint PASS')

if __name__=='__main__':
    try:os.nice(5)
    except OSError:pass
    main()
