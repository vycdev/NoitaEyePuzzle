"""Repair and rerun only the two failed verifier arms; retain valid K/R receipts."""
from cm1164_common import *
import cm1164_ladder as ladder
def call_v2(spec,cap,tag):
    if spec is None:return dict(status='CAPPED',complete=False,reason='Frozenparentnullconstructioncap'),None
    ip=G/f'inputs/{tag}_solver.json';op=G/f'outputs/{tag}.json';write(ip,spec|dict(seconds=cap-5));out=child('scripts/cm1164_z83_v2.py',[ip,op],cap,tag)
    if out['reason']=='CHILD_ERROR':raise RuntimeError('Implementation failure, not a search cap: '+str(out['log']))
    o=read(op) if out['reason']=='EXIT' else dict(status='CAPPED',complete=False,reason=out['reason'],first_death=None)
    seal=dict(input=pin(ip),output=pin(op) if op.exists() else None,monitor=out);write(G/f'outputs/{tag}_seal.json',seal);return o,seal
def main():
    clock('stage2_prefix_repair_before');old=read(R/'LADDER1164.json');previous_gate=read(R/'OWNER_GATE1164.json')
    write(R/'LADDER_INITIAL1164.json',old);write(R/'OWNER_GATE_INITIAL1164.json',previous_gate)
    o=child('scripts/cm1164_controls_v2.py',[],120,'controls_prefix_repair')
    if o['reason'] in ('TIME','MEMORY'):o=child('scripts/cm1164_controls_v2.py',[],600,'controls_prefix_repair_rerun')
    assert o['reason']=='EXIT';assert read(R/'CONTROLS_V2_1164.json')['status']=='PASS'
    delta=dict(status='FROZEN_BEFORE_REPAIRED_ARM_RERUNS_AND_ANY_GATE',initial=pin(R/'LADDER_INITIAL1164.json'),controls=pin(R/'CONTROLS_V2_1164.json'),wrapper=pin(ROOT/'scripts/cm1164_z83_v2.py'),original=pin(ROOT/'scripts/cm1164_z83.py'),repaired_rungs=['C24','C12'],unchanged_rungs=['K','R'],model_and_selection_unchanged=True,reason='Successful truncated-prefix witnesses crashed when verifier checked unobserved crib suffix rows. Four calls exitedCHILD_ERROR. Their priorCAPPEDlabelsareimplementationerrors,notcapsorverdicts. Baselinefilesandmonitorreceiptsremainpreserved.',caps=dict(plant=600,null=300),case_seeds=[1164100000,1164100001],null_seeds=[1164150000,1164150001],gate_seeds=list(range(1164400000,1164400004)),freshness='Rerunsofexistingdevelopmentladder,notfreshvalidation. Anygatewoulduseunchangedreservedfreshcasesafterthisfreeze.',Eye='Original no-crib consumer remains unchanged and is the only eligibleactualEyeconsumer; repairedcribgateswouldbeweaker and do notauthorizeciphertext-onlyrecovery.')
    write(R/'PREFIX_REPAIR_FREEZE1164.json',delta);checkpoint('stage2 prefix verifier error audit controls and frozen repaired-rung reruns')
    cases=read(R/'LADDER_INPUT_SEAL1164.json')['rows'];updated={r['rung']:r for r in old['rows']}
    for rung in ('C24','C12'):
        plants=[];nulls=[];seals=[]
        for case,row in enumerate(cases):
            o,s=call_v2(ladder.spec_for(row,rung),600,f'ladder_v2_{rung}_plant{case}');no,ns=call_v2(ladder.spec_for(row,rung,True),300,f'ladder_v2_{rung}_null{case}');seals.extend([s,ns]);write(R/f'LADDER_V2_{rung}_OUTPUT_SEAL1164.json',dict(seals=seals,sealed_before_this_accuracy_grade=True))
            g=ladder.grade(row,o);ng=ladder.grade_null(no);plants.append(g);nulls.append(ng)
            if case==0 and (not g['success'] or ng['readable'] or not ng['tested']):break
        powered=len(plants)==2 and all(p['success'] for p in plants) and all(n['tested'] and not n['readable'] for n in nulls)
        updated[rung]=dict(rung=rung,status='FULL_POWERED' if powered else 'WALL',plants=plants,nulls=nulls,unrun_plants=2-len(plants),naming_supplied=False,known_letters=151 if rung=='C24' else 91,consumer='PREFIX_VERIFIER_V2',development_replay=True)
        rows=[updated[k] for k in ('K','C24','C12','R')];write(R/'LADDER1164.json',dict(design='ADDITIVE_Z83',rows=rows,Lstar=min((r['known_letters'] for r in rows if r['status']=='FULL_POWERED' and r['rung']!='K'),default=None),K_oracle_separate=True,prefix_repair=pin(R/'PREFIX_REPAIR_FREEZE1164.json')));clock('stage2_repaired_rung_complete',rung=rung,status=updated[rung]['status'],correct=[p['correct'] for p in plants])
    powered=next((updated[k]['rung'] for k in ('C12','C24') if updated[k]['status']=='FULL_POWERED'),None)
    if previous_gate['status'] in ('GATE_PASS','GATE_FAIL'):
        # Already-revealed gate cases may not be reused for another rung.
        write(R/'OWNER_GATE1164.json',previous_gate|dict(prefix_repair=pin(R/'PREFIX_REPAIR_FREEZE1164.json'),weaker_gate_not_reused=True))
    elif powered:
        # Gate's call adapter is frozen here; it uses precisely the repaired
        # verifier already checked above, with the same model and budgets.
        write(R/'GATE_ADAPTER1164.json',dict(status='FROZEN_BEFORE_GATE_GENERATION',rung=powered,repair=pin(R/'PREFIX_REPAIR_FREEZE1164.json'),consumer=pin(ROOT/'scripts/cm1164_z83_v2.py'),controller=pin(ROOT/'scripts/cm1164_repair_ladder.py'),model=pin(ROOT/'scripts/cm1164_z83.py'),plant_cap_seconds=600,null_cap_seconds=300,selection_unchanged=True))
        checkpoint('freeze exact repaired-crib gate adapter before fresh gate plants')
        ladder.call=call_v2;ladder.gate(powered)
        write(R/'OWNER_GATE1164.json',read(R/'OWNER_GATE1164.json')|dict(adapter=pin(R/'GATE_ADAPTER1164.json')))
    else:write(R/'OWNER_GATE1164.json',dict(status='NOT_POWERED',plants_generated=0,nulls_generated=0,correct_counts=[],reason='No unknown-key rungFULL_POWEREDafterprefixverifierrepair;initialfourCHILD_ERRORcallsnotcountedascaps.',repair=pin(R/'PREFIX_REPAIR_FREEZE1164.json')))
    clock('stage2_prefix_repair_complete');checkpoint('stage2 repaired crib-rung outcomes and owner gate disposition')
if __name__=='__main__':main()
