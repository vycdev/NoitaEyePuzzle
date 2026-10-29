"""Post-answer R0 diagnosis only. Never selects or regrades frozen outputs."""
import sys
sys.dont_write_bytecode=True
import copy,itertools,json,math
from cycle3_propagation_run_20261029 import ROOT,OUT,GEN,put,pin,clock,verify_freeze,canon,actions,physical,decode,legal
def main():
    clock('before R0 stop and debug');protocol=verify_freeze();results=json.loads((OUT/'R0_RESULTS.json').read_text());rows=[]
    for spec,row in zip(protocol['cases']['pilot'],results['rows']):
        ans=json.loads((GEN/'evaluator'/f"{spec['id']}.json").read_text());selected=json.loads((GEN/'outputs'/f"R0_{spec['id']}.json").read_text())['key'];true=canon(ans['key'])
        legal(selected);assert selected['read']==true['read'] and actions(selected)==actions(true)
        assert [physical(true,q) for q in ans['plaintext']]==ans['ciphertext']
        mapping={};inverse={};aa=actions(true)
        for pt,ct in zip(ans['plaintext'][:2],ans['ciphertext'][:2]):
            d=list(range(83))
            for a,c in zip(pt,ct):
                origin=d[true['read'][a]]
                assert mapping.get(origin,c)==c and inverse.get(c,origin)==origin
                mapping[origin]=c;inverse[c]=origin;d=[d[x] for x in aa[a]]
        free=[p for p in range(83) if p not in mapping];different=[p for p in range(83) if selected['deck'][p]!=true['deck'][p]]
        assert set(different)<=set(free)
        assert all(selected['deck'][p]==c for p,c in mapping.items())
        recovered=decode(selected,ans['ciphertext'][2]);assert recovered is not None
        differences=[t for t,(a,b) in enumerate(zip(recovered,ans['plaintext'][2])) if a!=b]
        unseen=[t for t,c in enumerate(ans['ciphertext'][2]) if c not in inverse]
        # Enumerate only a declared local neighborhood, not all feasible completions.
        distinct={tuple(selected['deck']):tuple(recovered),tuple(true['deck']):tuple(ans['plaintext'][2])};valid_swaps=0;tested=0;witnesses=[]
        for x,y in itertools.combinations(free,2):
            alt=copy.deepcopy(selected);alt['deck'][x],alt['deck'][y]=alt['deck'][y],alt['deck'][x];tested+=1
            pt=decode(alt,ans['ciphertext'][2])
            if pt is None:continue
            assert [physical(alt,q) for q in ans['plaintext'][:2]+[pt]]==ans['ciphertext'][:3];legal(alt)
            distinct[tuple(alt['deck'])]=tuple(pt);valid_swaps+=1
            if len(witnesses)<16:witnesses.append(dict(key=alt,heldout=pt,legal=True,reencrypts=True))
        cert=GEN/'outputs'/f"DEBUG_{spec['id']}.json";cert.write_text(json.dumps(dict(witnesses=witnesses,post_answer=True))+'\n')
        rows.append(dict(id=spec['id'],known_characters=200,known_deck_entries=len(mapping),unknown_deck_entries=len(free),exact_training_deck_completions=str(math.factorial(len(free))),log2_training_completions=math.lgamma(len(free)+1)/math.log(2),selected_deck_discrepancies=len(different),all_deck_discrepancies_unobserved=True,actions_and_readers_identical_to_planted=True,heldout_correct=117-len(differences),heldout_errors=len(differences),heldout_errors_on_previously_unseen_cipher_labels=len(set(differences)&set(unseen)),heldout_errors_after_path_changes_on_seen_labels=len(set(differences)-set(unseen)),heldout_training_unseen_labels=len(unseen),local_deck_swaps_tested=tested,local_valid_swaps=valid_swaps,certified_feasible_keys_at_least=len(distinct),certified_distinct_heldout_texts_at_least=len(set(distinct.values())),full_key_replay_characters=1027,certificate=pin(cert)))
    put('R0_DEBUG.json',dict(rows=rows,post_answer=True,frozen_outputs_unchanged=True,recovery_credit=0,conclusion='Physical update and gauge pass. A200-character crib leaves an exactly counted free initial-deck permutation, even with every reader/action supplied. Alphabet-only heldout constraints admit distinct legal texts. First valid completion fails the98% threshold on3/4 plants; this is observed non-identification and selection failure, not a propagation timeout.',clock=clock('R0 debug checkpoint')))
    put('NOT_RUN.json',dict(R1='NOT_RUN',R2='NOT_RUN',stage2='NOT_RUN',dose_curve='NOT_RUN',reason='User requires R0 success4/4 before advancing. Re-encryption is4/4 but the stated throughout>=98% heldout target is only1/4. Stop and debug obeyed; no frozen first-witness selection retuned.',protocol_interpretation_correction='Pre-plant protocol separated R0 sanity consistency4/4 from the>=98% rung target. The user says the target applies throughout; the stricter user stop takes precedence.',R1_successes=None,R2_successes=None,stage2_successes=None,smallest_working_dose=None,owner_gate_credit=0,eye_reads=0,eye_hashes=0))
    print(json.dumps(rows,indent=2))
if __name__=='__main__':main()
