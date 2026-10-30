"""Decisive separately evaluated cross-input fork counterexample.

Stage1's same-input merge theorem is correct; its no-eligible-escape inference
does not follow. A plaintext fork compares TWO input transitions, not one.
This checker imports Stage2 only. No Stage1 code or research inputs.
"""
import itertools as it
import json
from pathlib import Path
import check496 as C

D=Path(__file__).resolve().parent


def main():
    C.clock('stage2_cross_input_fork_before')
    # S3 acts on a natural 3-orbit and a sign 2-orbit, with no unused outputs.
    h=(2,1,0,4,3)
    k=(2,0,1,3,4)
    elements=C.closure([h,k],5)
    assert len(elements)==6
    readers=[0,3,1]
    L,T=C.permutation_fixture(elements,readers,[h,h,k])
    q=C.analyze(L,T,5,brute=True)
    assert q['generated_group_order']==6 and q['realized_maps']==6
    assert q['one_tick_state_merges']==0  # each SAME-input transition is a bijection
    assert q['group_noncommuting_unordered_pairs']==9
    assert all(T[s][0]==T[s][1] and L[s][0]!=L[s][1] for s in range(6))
    # Every state is reachable from one fixed reset, with a supplied path.
    reached={0:()};todo=[0]
    for s in todo:
        for x,t in enumerate(T[s]):
            if t not in reached:
                reached[t]=reached[s]+(x,)
                todo.append(t)
    assert len(reached)==6
    # Check the FULL global output action and transition covariance directly.
    ix={g:i for i,g in enumerate(elements)}
    equivariance_checks=0
    for sigma,g,x in it.product(elements,elements,range(3)):
        s,t=ix[g],ix[C.comp(sigma,g)]
        assert L[t][x]==sigma[L[s][x]]
        assert T[t][x]==ix[C.comp(sigma,elements[T[s][x]])]
        equivariance_checks+=1
    # Prefix (0) versus prefix (1), then every common suffix through length10.
    fork_checks=0
    for s in range(6):
        for length in range(11):
            for suffix in it.product(range(3),repeat=length):
                a,sa=C.trace(L,T,s,(0,)+suffix)
                b,sb=C.trace(L,T,s,(1,)+suffix)
                assert a[0]!=b[0] and a[1:]==b[1:] and sa==sb
                fork_checks+=1
    q.update(bank=L,transition=T,output_group=elements,readers=readers,
             actions=[h,h,k],reachable_from_reset={str(s):list(w) for s,w in reached.items()},
             global_action_checks=equivariance_checks,
             distinct_output_fork_common_suffix_checks=fork_checks,
             branch_letter_pair=[0,1],resynchronisation='same next state at the fork, identical outputs from the next position',
             initial_key_cardinality=6,initial_key_bits=__import__('math').log2(6),
             all_outputs_used_from_every_state=True,
             first10_from_reset_branch0=C.trace(L,T,0,(0,)+(2,0,1)*3)[0],
             first10_from_reset_branch1=C.trace(L,T,0,(1,)+(2,0,1)*3)[0])
    C.dump(D/'CROSS_INPUT_FORK.json',q)
    # Preserve the earlier provisional status, as a correction alongside it.
    old=D/'STAGE2_STATUS.json'
    saved=D/'STAGE2_INITIAL_STATUS.json'
    if not saved.exists():saved.write_bytes(old.read_bytes())
    C.dump(old,dict(status='THEOREM_FALSE',verdict='THEOREM_FALSE',
          failed_statement='Stage1 no-eligible-escape inference from same-input reversibility',
          counterexample='six states, five outputs, three inputs; faithful global S3; duplicate h0=h1 with different read labels',
          preserved_theorems=['T1 with exhaustive abelian covariance assumption',
                               'T2 corrected plaintext/output memory distinction',
                               'T3 same-input nontrivial pair cannot merge under future coverage'],
          blocker_stages3_4='Owner task says any Stage2 disagreement means THEOREM_FALSE and stop after Stage2',
          pilot_run=False,main_run=False,namespace496000000_consumed=False))
    C.clock('stage2_cross_input_fork_checkpoint')


if __name__=='__main__':main()
