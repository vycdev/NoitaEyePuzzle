"""Conservative adapter for future puzzle marathons.
Ciphertext equality-pattern matches are not certified source copies. Without
independent copy provenance, a group obstruction is CONDITIONAL_ONLY and must
never exclude a complete cipher recipe or authorize/revoke a recovery gate.
"""
from rt1065_screen import independent_detect,getmaps,predicates

def safe_screen(ciphertext,plaintext=None,context_radius=0,check_blocks=False):
    hits=independent_detect(ciphertext)
    if plaintext is None:
        return dict(status='CONDITIONAL_ONLY',machine_excluded=False,detected_windows=len(hits),reason='No independent equal-plaintext/equal-context proof for these detector windows. Step1065 true-machine controls demonstrate false exclusions.',maps=hits)
    assert len(plaintext)==len(ciphertext) and all(len(a)==len(b) for a,b in zip(plaintext,ciphertext))
    certified=[];rejected=[]
    for k,h in enumerate(hits):
        i,j,s,u,t,v=[h[q] for q in ['i','j','s','u','t','v']]
        enough=s>=context_radius and u>=context_radius
        equal=enough and plaintext[i][s-context_radius:t]==plaintext[j][u-context_radius:v]
        (certified if equal else rejected).append(k)
    if not certified:return dict(status='NO_CERTIFIED_COPIES',machine_excluded=False,certified=[],rejected=rejected)
    result=predicates([hits[k] for k in certified],blocks=check_blocks)
    return dict(status='CERTIFIED_COPY_PREMISE_ONLY',machine_excluded=False,certified=certified,rejected=rejected,context_radius=context_radius,invariants=result,reason='A refutation applies to this supplied plaintext/copy hypothesis. It excludes an unknown-source cipher only if the copy premise has independently been proved for every candidate source. Exhaustive decoder results have a separate scope.')
