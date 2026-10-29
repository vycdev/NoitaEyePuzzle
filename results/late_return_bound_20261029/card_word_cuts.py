"""Source-aware necessary inequalities for a fixed-action collision lift.

If a label returns within one message from s to t, the inverse action word
w=pt[s:t] carries r(pt[s]) to r(pt[t]). The word includes its starting
letter. Across any occurrences of the same w (even in different messages),
two such returns cannot have different endpoint letters. Therefore
R_occ1+R_occ2<=1 whenever their action words agree and endpoints differ.
This is valid for every fixed key and hence also after expectation.
"""
from common import *
from fractions import Fraction as F
from itertools import combinations

def separate(pt,S):
    seen={};violations=[]
    for body,(word,cipher) in enumerate(zip(pt,S)):
        for s,t in combinations(range(len(word)),2):
            if cipher[s]!=cipher[t]:continue
            w=tuple(word[s:t]);end=word[t]
            obs=dict(body=body,s=s,t=t,start=word[s],end=end,label=cipher[s])
            if w in seen and seen[w]['end']!=end:
                violations.append(dict(action_word=list(w),left=seen[w],right=obs,
                    cut='R_left + R_right <= 1',observed_left=1,observed_right=1))
                if len(violations)==8:return violations
            seen.setdefault(w,obs)
    return violations

def main():
    clock('Stage2 source-aware card-word cuts before')
    q=json.loads((GEN/'inputs.jsonl').read_text().splitlines()[0])
    original=json.loads((GEN/'relaxation_words.json').read_text())
    optimal=json.loads((GEN/'partition_optimal_words.json').read_text())
    # Original saved physical packet is reconstructed, not read from target.
    from validate import physical
    actual=physical(q['key'],q['pt'])
    assert not separate(q['pt'],actual)
    old=separate(q['pt'],original);new=separate(q['pt'],optimal)
    assert new
    dump('CARD_WORD_CUTS.json',dict(status='VALID_SOURCE_AWARE_CUTS',
        source_packet=q['trial'],saved_actual_control_violations=0,
        original_relaxation_violations=old,optimal_relaxation_violations=new,
        optimal_relaxation_not_action_realizable=True,
        proof='Each repeated physical label starts at the same keyed reader for the first letter of w; one fixed inverse word maps that site to one site; injective readers force the endpoint letter to be unique.',
        inequality='For identical plaintext action words w but different endpoint letters, within-message return indicators sum to at most1, even if the returning labels or source bodies differ.',
        scope='necessary fixed-letter-action constraints; no independence assumption; expectations over any source-independent key law preserve the inequality; not sufficient for realization',
        next_step='include these source-history cuts in a collision/transfer relaxation before optimizing at the full source law'))
    clock('Stage2 source-aware card-word cut checkpoint PASS')

if __name__=='__main__':main()
