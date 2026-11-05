"""Apply the owner's literal median tie-break to each arm's first passing rung."""
from an1063_common import *
def record_rule():
    write(R/'SELECTION_RULE1063.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_ladder_answer_grading=not (R/'LADDER1063.json').exists(),authority='Owner task: an arm passes at the smallest budget with>=3/4 owner success and a silent null; if both pass take the lower median emission time.',implementation_qualification='Initial local freeze/grade helper sorts all passing cells by budget before median. That could differ when arms first pass at different rungs. Preserve that frozen receipt/code; this adapter applies the owner instruction without changing solver, source, inputs, budgets or success counts. Development is not owner-gate credit.',median='Median of successful first-emission times at that arm first passing rung, as declared in the original local freeze. Ties chooseA.'))
def main():
    clock('ladder_selection_before');x=read(R/'LADDER1063.json');choices=[]
    for arm in ['A','B']:
        passed=[z for z in x['table'] if z['arm']==arm and z['status']=='LADDER_PASS']
        if passed:choices.append(min(passed,key=lambda z:z['budget']))
    selected=min(choices,key=lambda z:(z['median_emission_seconds'],z['arm'])) if choices else None
    write(R/'LADDER_SELECTION1063.json',dict(status='LADDER_PASS' if selected else x['status'],selected=selected,per_arm_first_passes=choices,original_helper_selected=x['selected'],differs_from_helper=selected!=x['selected'],gate_admitted=bool(selected),rule=pin(R/'SELECTION_RULE1063.json')))
    clock('ladder_selection_checkpoint',selected=selected)
def freeze_gate():
    clock('stage3_freeze_before');choice=read(R/'LADDER_SELECTION1063.json');assert choice['gate_admitted'];selected=choice['selected'];f=read(R/'LADDER_FREEZE1063.json')
    write(R/'GATE_FREEZE1063.json',dict(status='FROZEN_BEFORE_GATE_PLANTS',arm=selected['arm'],cap=selected['budget'],root_slice=f['arms'][selected['arm']]['root_slice'],files=f['files'],crib_shape=SHAPE,plants=4,nulls=4,source=f['source'],success_rule=f['success_rule'],selected=selected,selection=pin(R/'LADDER_SELECTION1063.json'),all_outputs_sealed_before_answers=True))
    clock('stage3_freeze_checkpoint',arm=selected['arm'],budget=selected['budget'])
if __name__=='__main__':globals()[sys.argv[1] if len(sys.argv)>1 else 'main']()
