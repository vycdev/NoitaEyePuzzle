"""Freeze and grade the conditional synthetic-only development ladder/gate."""
from an1063_common import *
from an1063_ladder import call
def freeze_ladder():
    clock('stage2_freeze_before');grades=read(R/'PILOT_GRADES1063.json');assert grades['ladder_admitted']
    assert read(R/'CONTROLS1063.json')['status']=='PASS'
    assert read(R/'FRESHNESS_CORRECTED1063.json')['status']=='PASS'
    anatomy=read(R/'ANATOMY1063.json');emissions=[t for r in anatomy['rows'] for st in r['stages'] for t in st['emission_seconds']]
    assert emissions
    # Preserve a complete60-second opportunity: the only prior candidates used55-58s.
    slice_seconds=60
    files=[pin(ROOT/'scripts'/p) for p in ['an1063_common.py','an1063_engine.cpp','an1063_ladder.py','an1063_plants.py','an1063_campaign.py','tp1057_plants.py','mt1053_plants.py','gp1040_plants.py','mt1053_ties.py','gr1029_helpers.py','m76_1025_null.cpp','a27_eye947_detect759.cpp','rt1052_physical.py']]
    files.extend([pin(G/'engine'),pin(OLD/'generated/tables/A27.actions'),pin(OLD/'generated/tables/A27_order5.bin'),pin(OLD/'generated/tables/A4_A27.logs')])
    write(R/'LADDER_FREEZE1063.json',dict(status='FROZEN_BEFORE_NEW_PLANTS',cap=360,budgets=[60,180,360],arms=dict(A=dict(root_slice=0,policy='Native P1 first-surviving-root policy'),B=dict(root_slice=slice_seconds,policy='Cycle all729roots in1048own-input return order; each legalroot receives at most60seconds per turn, with current/best state preserved; rejectedroots advance immediately; global360secondcap. No root cut or answer scheduling.')),slice_justification=dict(prior_emission_seconds=emissions,prior_true_root_ranks=[249,123,183,92],prior_48_letter_true_roots_visited='4/4inbotharms; solelegalrootinall4',rule='Prior54-57second emissions justify a full60second slice. All true roots lie beyond top30, so no truncation. A sole surviving root must retain state and receive subsequent turns until globalcap; otherwise this would be an unequal60vs360time comparison. Root-starvation explanation is already unsupported on1057.'),crib_shape=SHAPE,plants=4,nulls=2,null_assignment='parent0nulltoA,parent1nulltoB',source='Unchanged1057margin0builder, all18copies/36forks; retainallfourregardlessvisibility',seeds=dict(development='source1063200000+i,key1063210000+i,null1063220000+i,search1063230000+i',gate='source1063500000+i,key1063510000+i,null1063520000+i,search1063530000+i'),success_rule='At smallest60/180/360budget: >=3/4 firstemissions meet98%andcertifiedequivalence/all9bodyreencryption; no ownnull emission atthatbudget. Uniqueplaintextrequires exact.',selection='Ifbothpassatdifferentbudgets selectsmallestbudget; ifsamebudget selectlower medianfirstemissiontime, Atie. No retuning.',failure='<=1/4LADDER_WEAK,2/4LADDER_PARTIAL;no gate unless pass.',files=files,procedural_separation=True,controls=pin(R/'CONTROLS1063.json')))
    clock('stage2_freeze_checkpoint',slice_seconds=slice_seconds)
def run(role):
    clock(role+'_search_before');fr=read(R/('LADDER_FREEZE1063.json' if role=='development' else 'GATE_FREEZE1063.json'))
    for p in fr['files']:assert sha(p['path'])==p['sha256'],p['path']
    inputs=read(R/f'{role.upper()}_INPUT_SEAL1063.json');streams=[]
    for kind in ['null','plant']:
        for c in [v for v in inputs['cases'] if v['kind']==kind]:
            arms=[c['arm']] if kind=='null' else ['A','B'] if role=='development' else [fr['arm']]
            for arm in arms:
                assert clock('campaign_call_before',role=role,case=c['name'],arm=arm)+(fr['cap']+30)/60 < (115 if role=='development' else 175)
                p=read(c['packet']['path']);order=read(c['order']['path'])['order'];slice_seconds=fr['arms'][arm]['root_slice'] if role=='development' else fr['root_slice']
                st,out=call(c['name']+'_'+arm,p,order,slice_seconds)
                streams.append(dict(case=c['name'],kind=kind,arm=arm,stage=st));write(R/f'{role.upper()}_PROGRESS1063.json',dict(streams=streams,answers_compared=False))
                clock('campaign_call_checkpoint',role=role,case=c['name'],arm=arm,emissions=st['emissions'])
    expected=10 if role=='development' else 8;assert len(streams)==expected
    write(R/f'{role.upper()}_OUTPUT_SEAL1063.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),streams=streams,complete=True,answers_compared=False))
    clock(role+'_outputs_sealed',streams=len(streams))
def grade(role):
    clock(role+'_grading_before');seal=read(R/f'{role.upper()}_OUTPUT_SEAL1063.json');assert seal['complete']
    cases={c['name']:c for c in read(R/f'{role.upper()}_INPUT_SEAL1063.json')['cases']};rows=[];anatomy=[]
    for s in seal['streams']:
        c=cases[s['case']];p=read(c['packet']['path']);st=s['stage'];assert sha(st['output']['path'])==st['output']['sha256'];out=[json.loads(v) for v in Path(st['output']['path']).read_text().splitlines()];hs=[v for v in out if v['type']=='witness']
        r=dict(case=s['case'],kind=s['kind'],arm=s['arm'],emissions=len(hs),owner_pass=False,first_emission_seconds=hs[0]['seconds_at_emit'] if hs else None,grade='NO_EMISSION')
        for h in hs:
            text=decode_legal(h['keyword'],h['q'],p['ct'],p['cr'],27);assert text is not None and encrypt(h['keyword'],h['q'],text,27)==p['ct']
            if c['kind']=='plant':
                a=read(c['answer']['path']);correct=sum(x==y for b,d in zip(text,a['text']) for x,y in zip(b,d))
                r.update(correct=correct,accuracy=correct/1027,owner_pass=correct>=1007,grade='TRUE' if correct>=1007 else 'FALSE_LEGAL',equivalence_certified=True,nine_body_reencryption=True,exact=correct==1027)
        if c['kind']=='plant':
            a=read(c['answer']['path']);rid=a['w'][0]*27+a['w'][1];rr=[v for v in out if v['type']=='root'];true=[v for v in rr if v['keyword']==a['w']];q=st['summary']['best_q']
            anatomy.append(dict(case=c['name'],arm=s['arm'],true_root_rank=read(c['order']['path'])['order'].index(rid)+1,true_root_visited=bool(true),true_root_legal=any(v['legal'] for v in true),root_count=len(rr),per_root_seconds=[v for v in out if v['type']=='root_finish'],best_keyword=st['summary']['best_keyword'],best_names_right=sum(v==a['q'][i] for i,v in enumerate(q)),visibility=c['visibility']))
        rows.append(r)
    if role=='development':
        table=[];passing=[]
        for arm in ['A','B']:
            pos=[r for r in rows if r['kind']=='plant' and r['arm']==arm];neg=[r for r in rows if r['kind']=='null' and r['arm']==arm]
            for budget in [60,180,360]:
                true=sum(r['owner_pass'] and r['first_emission_seconds']<=budget for r in pos);nulls=sum(r['emissions'] and r['first_emission_seconds']<=budget for r in neg);emits=[r['first_emission_seconds'] for r in pos if r['owner_pass'] and r['first_emission_seconds']<=budget]
                median=sorted(emits)[len(emits)//2] if len(emits)%2 else (sum(sorted(emits)[len(emits)//2-1:len(emits)//2+1])/2 if emits else None)
                z=dict(arm=arm,budget=budget,owner_passes=true,plants=4,null_emissions=nulls,nulls=1,status='LADDER_PASS' if true>=3 and nulls==0 else 'LADDER_PARTIAL' if true==2 else 'LADDER_WEAK' if true<=1 else 'NULL_FAIL',median_emission_seconds=median)
                table.append(z)
                if z['status']=='LADDER_PASS':passing.append(z)
        selected=min(passing,key=lambda z:(z['budget'],z['median_emission_seconds'],z['arm'])) if passing else None
        write(R/'LADDER1063.json',dict(status='LADDER_PASS' if selected else 'LADDER_PARTIAL' if any(z['owner_passes']==2 for z in table) else 'LADDER_WEAK',table=table,rows=rows,selected=selected,gate_admitted=bool(selected),output_seal=pin(R/'DEVELOPMENT_OUTPUT_SEAL1063.json'),owner_gate_credit=0))
    else:
        budget=read(R/'GATE_FREEZE1063.json')['cap']
        for r in rows:
            if r['kind']=='plant' and r['owner_pass'] and r['first_emission_seconds']>budget:r['owner_pass']=False;r['grade']='OUTSIDE_FROZEN_BUDGET'
        true=sum(r['owner_pass'] for r in rows if r['kind']=='plant');nulls=sum(r['emissions'] for r in rows if r['kind']=='null');write(R/'GATE1063.json',dict(status='PASS' if true>=3 and nulls==0 else 'FAIL',owner_passes=true,plants=4,nulls=4,null_emissions=nulls,rows=rows,output_seal=pin(R/'GATE_OUTPUT_SEAL1063.json')))
    write(R/f'{role.upper()}_ANATOMY1063.json',dict(rows=anatomy));clock(role+'_checkpoint')
def freeze_gate():
    clock('stage3_freeze_before');ladder=read(R/'LADDER1063.json');assert ladder['gate_admitted'];chosen=ladder['selected'];f=read(R/'LADDER_FREEZE1063.json')
    write(R/'GATE_FREEZE1063.json',dict(status='FROZEN_BEFORE_GATE_PLANTS',arm=chosen['arm'],cap=chosen['budget'],root_slice=f['arms'][chosen['arm']]['root_slice'],files=f['files'],crib_shape=SHAPE,plants=4,nulls=4,source=f['source'],success_rule=f['success_rule'],selected=chosen,all_outputs_sealed_before_answers=True))
    clock('stage3_freeze_checkpoint',arm=chosen['arm'],budget=chosen['budget'])
if __name__=='__main__':
    if sys.argv[1] in ['run','grade']:globals()[sys.argv[1]](sys.argv[2])
    else:globals()[sys.argv[1]]()
