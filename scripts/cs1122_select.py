"""Seal fixed-selector plaintext choices before any planted answer is opened."""
from cs1122_evaluate import *
def preselect(phase):
    assert phase in ['pilot','gate'];clock(f'{phase}_selection_before_answers');seal=read(R/f'{phase.upper()}_INPUT_SEAL1122.json');outname='COMPLETION_OUTPUT_SEAL1122.json' if phase=='pilot' and (R/'COMPLETION_OUTPUT_SEAL1122.json').exists() else f'{phase.upper()}_OUTPUT_SEAL1122.json';outputs=output_seal(outname);rows=outputs['rows'];ids=IDS if phase=='pilot' else read(R/'GATE_FREEZE1122.json')['members'];members={r['uid']:r['model'] for r in read(R/'MEMBERS1122.json') if r['uid'] in ids};rungs=RUNGS if phase=='pilot' else [read(R/'GATE_FREEZE1122.json')['rung']];plants=[];nulls=[]
    for rung in rungs:
        for i,p in enumerate(seal['cases']):
            ct=read(ROOT/p['packet']['path'])['ciphertext'];rr=[r for r in rows if r['kind']=='true' and r['case']==i and r['rung']==rung];selected,readable,artifact=group_select(members,ct,rr,f'{phase}_plant_r{rung}_{i}');plants.append(dict(rung=rung,case=i,selection=artifact,readable_candidates=readable,all_members_decisive=len(rr)==len(ids) and all(r['result']['status'] in ['COMPLETE','EMPTY'] for r in rr)))
    if phase=='gate':
        for i,p in enumerate(seal['nulls']):
            ct=read(ROOT/p['packet']['path'])['ciphertext'];rr=[r for r in rows if r['kind']=='null' and r['case']==i];selected,readable,artifact=group_select(members,ct,rr,f'gate_null{i}');nulls.append(dict(case=i,selection=artifact,readable_candidates=readable))
    else:
        # POWEREDpilotnulls require zero keys. Review any complete nonempty set
        # as well; capped sets remain unresolved and cannot earn null credit.
        for row in rows:
            if row['kind']!='null' or row['result']['status']!='COMPLETE':continue
            ct=read(ROOT/seal['nulls'][row['case']]['packet']['path'])['ciphertext'];selected,readable,artifact=group_select(members,ct,[row],f'pilot_null_r{row["rung"]}_{row["case"]}_c{row["crib_index"]}_u{row["uid"]}');nulls.append(dict(rung=row['rung'],case=row['case'],crib_index=row['crib_index'],uid=row['uid'],selection=artifact,readable_candidates=readable))
    write(R/f'{phase.upper()}_SELECTION_SEAL1122.json',dict(status='SEALED_BEFORE_ANSWER_ACCESS',phase=phase,search_outputs=pin(R/outname),selector=pin(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json'),scorer=pin(ROOT/'results/free_select_1076_20261105/SCORER1076.json'),plants=plants,nulls=nulls,answers_read=0,selection_rule='Maximum unchangedSELECTOR1076score over every complete canonical key in every trial member; deterministic text/uid/key ties. Any capped member makes full hidden-member selection unresolved.',separation='The selector receives ciphertext and emitted key sets only, never answer-file paths or contents. Sealed native key sets and all selected texts are pushed before grading. Procedural separation, no OS isolation claim.'))
    clock(f'{phase}_selection_sealed',plants=len(plants),null_selections=len(nulls));checkpoint(f'{phase} seal all selected plaintexts before planted-answer access')
if __name__=='__main__':preselect(sys.argv[1])
