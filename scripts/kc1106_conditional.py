"""Close conditional Eye/gate stages only when the frozen pilot admits none."""
from kc1106_common import *
from kc1106_model import NAMES
def main():
    powers=[]
    for K in [2,3]:
        p=R/f'POWER_K{K}_1106.json'
        if p.exists():
            z=read(p);assert z['complete'];powers.extend(z['rows'])
    assert powers and not any(r['powered'] for r in powers),'A powered recipe requires the actual frozen conditional stages, not this skip closer.'
    clock('stage3_before');rows=[]
    for K in [2,3]:
        for name in NAMES:
            r=next((r for r in powers if r['K']==K and r['recipe']==name),None)
            rows.append(dict(recipe=name,K=K,verdict='NOT_RUN_POWER_FAILED' if r else 'NOT_RUN_K3_NOT_PRICED',power_verdict=r['verdict'] if r else None,plants_SAT=r['plants_SAT'] if r else None,nulls_UNSAT=r['nulls_UNSAT'] if r else None,Eye_core=None,open_h_count=None))
    write(R/'EYE_LEGALITY1106.json',dict(status='NOT_RUN_CONDITIONAL_RULE',rows=rows,Eye_input_read=False,Eye_input_hashed=False,Eye_calls=0,parent_null_calls=0,reason='No recipe met frozen Stage2 requirement: both plantsSAT and>=3/4nulls provenUNSAT. UNKNOWN cannot authorize Eye access. No Eye/core/open-map count or comparison with Eye-parent nulls is inferred.'))
    clock('stage3_complete',Eye_calls=0,powered_recipes=0);checkpoint('stage3 close Eye legality stage under failed synthetic power prerequisite')
    clock('stage4_before')
    write(R/'GATE1106.json',dict(status='NOT_RUN_CONDITIONAL_RULE',fresh_gate_plants=0,fresh_gate_nulls=0,owner_gate_passes=0,reason='No powered Eye-open recipe or Eye/null contrast; the owner recovery gate is not attempted or credited.'))
    clock('stage4_complete',gates=0);checkpoint('stage4 close unreleased fresh owner gate')
    clock('stage5_before')
    write(R/'EYE_SWEEP1106.json',dict(status='NOT_RUN_CONDITIONAL_RULE',Eye_sweeps=0,null_sweeps=0,selector_calls=0,readable_Eye_text=False,reason='No recipe passed3/4fresh owner gate; no Eye read, naming census, selector or decode sweep.'))
    clock('stage5_complete',Eye_sweeps=0);checkpoint('stage5 close unlicensed Eye decode sweep without input access')
if __name__=='__main__':main()
