"""Post-pilot control scope correction; no actual-input access or solver tuning."""
from common736 import *
from controls_b736 import toy_actions,physical,witness_check
from cp736 import solve as cp
from cnf736 import solve as cnf
import itertools
def pattern(s):
    names={};return tuple(names.setdefault(x,len(names)) for x in s)
def main():
    clock('B2_toy_scope_addendum_before')
    assert read(D/'STAGE_B.json')['verdict']=='RELAXATION_WEAK'
    assert not (D/'B_EYE_STARTED').exists()
    cells=[];checks=0;fixtures=[]
    patterns=sorted({pattern(s) for s in itertools.product(range(4),repeat=4)})
    for cell in read(G/'FROZEN_EYE_PROTOCOL.json')['catalogue']:
        acts=toy_actions(cell,4)
        if acts[3][0]!=acts[3][1]:continue
        cells.append(cell);possible=set()
        for bit in [0,1]:
            bits=[0,0,0,bit]
            for word in itertools.product(range(4),repeat=4):
                pt=[list(word)];S,_=physical(pt,bits,acts,list(range(11)))
                assert witness_check(S,pt,bits,acts)
                for i in range(4):
                    for j in range(i+1,4):
                        pos=2*word[j]
                        for a in reversed(word[i:j]):pos=acts[a][bits[a]][pos]
                        assert (pos==2*word[i])==(S[0][i]==S[0][j])
                possible.add(pattern(S[0]));checks+=1
        for p in patterns:
            q={'N':11,'A':4,'cell':cell,'actions':acts,'S':[list(p)],'gap':12}
            expected='SAT' if p in possible else 'UNSAT'
            enc=[cp(q,8),cnf(q,8)]
            fixtures.append({'cell':cell,'pattern':p,'expected':expected,'encoders':enc})
            assert all(z['status']==expected for z in enc),'FAILED_CONTROL: toy addendum value'
    assert len(cells)==2 and checks==1024
    save(D/'TOY_SCOPE_ADDENDUM_B.json',{'status':'PASS','post_pilot_before_any_B_Eye':True,'reason':'keys437 applies noninjective later-choice rejection only at N83; two N11 A4 cells were omitted using that stronger rule. Both selector-bit choices must be included as a soundness superset.','cells':cells,'additional_word_key_checks':checks,'combined_word_key_checks':22696+checks,'combined_legal_selector_tuples':120,'duplicate_action_choices_included':True,'additional_exact_pattern_fixtures':len(fixtures),'combined_exact_pattern_fixtures':60+len(fixtures),'fixtures':fixtures,'solver_source_changed':False,'power_pilot_repeated':False,'B_Eye_used':False})
    repairs=read(D/'REPAIR_LOG_B.json');assert len(repairs)==1
    repairs.append({'logic_fix':2,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'post_pilot_before_any_B_Eye':True,'failed_expectation':'Two degenerate N11 A4 cells were classified as illegal and omitted by the original exhaustive-control enumerator.','cause':'The constructor limits its distinct-later-action check to N83.','fix':'Include both bits in both omitted cells; exhaust1024additional word/key cases and30exact pattern fixtures in both unchanged encoders. Original receipts remain historical.','legal_key_excluded_by_relaxation':False,'solver_wrong_value':False,'power_verdict_unchanged':'RELAXATION_WEAK','gate_credit':0})
    save(D/'REPAIR_LOG_B.json',repairs)
    save(D/'CONTROLS_B_COMPLETED.json',{'status':'PASS','pre_pilot_receipt':'CONTROLS_B.json preserved unchanged','post_pilot_addendum':'TOY_SCOPE_ADDENDUM_B.json','plants':64,'plants_all_both_SAT':True,'combined_word_key_checks':23720,'combined_exact_pattern_fixtures':90,'combined_pattern_encoder_calls':180,'logic_fixes':2,'legal_key_excluded':False,'B_Eye_used':False,'no_gate_credit':True})
    clock('B2_toy_scope_addendum_checkpoint')
if __name__=='__main__':main()
