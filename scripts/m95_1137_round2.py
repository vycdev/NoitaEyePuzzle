"""Second round explicitly briefed by the first qualified kill table."""
from m95_1137_admission import *
from m95_1137_stage1 import DESCRIPTIONS
def main():
    clock('stage2_round2_proposals_before');old=read(R/'ADMISSION_QUALIFIED1137.json');assert old['round2_required'] and len(old['rows'])==16
    rows=[];nov=read(R/'NOVELTY1137.json')
    for i,model in enumerate(ROUND2,16):
        rule,prior=DESCRIPTIONS[model]
        rows.append(dict(id=model,index=i,round=2,persona=PERSONAS[i%5],novelty='NEW_COMPLETE_LOCAL_RULE' if model in NEW else 'EXTENSION',rule=rule,nearest_prior=prior,key_space=dict(mechanical='k0..3;2bits',naming='shared affine F83;6806namings',domain=27224,bits=math.log2(27224)),common_rule='Reset raw previous site82. Move by a context-dependent increment in1..82, emit the new raw site through identity chart before49. At49switch to the public body chart plus a fixed translation that fixes the clock48raw site. This guarantees no double at the switch. Source history resets per body. No persistent deck or R/TRT parity action.',kill_table_brief='Round1fails output flatness or coherent copied passages; keep only bounded source-context charts whose common copy increments synchronize after at most two leading letters (RUN_EDGE after the first source change). Then copied outputs are conjugated translations, with independent public tail charts able to make transport maps noncommuting.',certified_axis_exclusion='No round1class-wide mathematical exclusion was found; these repaired context-reader axes are not killed by a certified fact. All F,1054,241coreand49masktests are still required.'))
        nov['rows'].append(dict(id=model,credit=rows[-1]['novelty'],nearest_prior=prior,matching_rows=next(r['matching_rows'] for r in nov['rows'] if r['id']=='PAIR_POLY'),separation='Context rebuilt numeric increment chart; no parity swap-mask deck grammar or free source-naming fit.'))
    write(R/'ROUND2_PLAN1137.json',dict(rows=rows,count=8,new=4,brief=pin(R/'ADMISSION_QUALIFIED1137.json'),frozen_before_round2_calls=True,seeds='1137020000+100*d+case;two fixed training draws, mechanical0and1',mask_witness='Complete literal49-clock source pair; witness search over fixed27^3three-letter heads and two shared tail letters at each five-character gap. No witness is UNKNOWN, never UNSAT.'))
    write(R/'NOVELTY_ROUND2_1137.json',nov)
    checkpoint('stage2 freeze eight kill-table-informed context-reader proposals')
    results=screen_round(rows,2)
    allrows=old['rows']+results;write(R/'ADMISSION_FINAL1137.json',dict(rows=allrows,admitted=[r['id'] for r in allrows if r['status']=='ADMITTED'],proposals=24,new=12,rounds=2,Eye_reads=0))
    clock('stage2_complete',admitted=[r['id'] for r in allrows if r['status']=='ADMITTED'])
    checkpoint('stage2 complete both rounds exact admission and kill table')
if __name__=='__main__':main()
