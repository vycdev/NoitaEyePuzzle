"""Recheck a presentation-only branch before the second Eye freeze."""
from rj1130_free_sat import *
def main():
    clock('stage4_before_freezeB_recheck');rows=[]
    for i in range(6):
        m='STABLE_EXTRACT';rng=random.Random(1130120000+i);nm=list(range(5));rng.shuffle(nm);k=i%4;pt=[[rng.randrange(2)for _ in range(6+i%3)],[rng.randrange(2)for _ in range(5+i%2)]];base=encode(m,[k,1,0],pt,5,2);ct=[[nm[g]for g in r]for r in base]
        expected=set()
        for kk in range(4):
            for naming in itertools.permutations(range(5)):
                legal=literal_free(m,kk,naming,ct,5,2)is not None;assert literal_free_legal(m,kk,naming,ct,5,2)==legal
                if legal:expected.add((kk,tuple(naming)))
        # Exercise the actual Eye presentation label on reduced synthetic data.
        o=enumerate_free(m,ct,f'free_Eye_presentation_reduced_{i}',20,5,2,verify_clauses=True);actual={(w['mechanical'],tuple(w['naming']))for w in o['witnesses']};assert o['status']=='COMPLETE'and actual==expected and all('text'not in w for w in o['witnesses'])
        rows.append(dict(case=i,all480tuples_checked=True,legal_keys=len(expected),same_complete_key_set=True,plaintext_omitted=True))
    write(R/'FREE_RECHECK1130.json',dict(status='PASS',rows=rows,only_reduced_synthetic=True))
    old=next(r for r in read(R/'PILOT_FREEZE1130.json')['files']if r['path']=='scripts/rj1130_free_sat.py')
    write(R/'PRESENTATION_CHANGE1130.json',dict(status='PRESENTATION_ONLY_BEFORE_FREEZE_B',pilot_source=old,Eye_source=pin(ROOT/'scripts/rj1130_free_sat.py'),change='On labels beginningfree_Eye, legal naming witnesses omit plaintext arrays and independent checks return a boolean only. All SAT variables, key domain, necessary nogoods, search order and cap logic remain identical. Pilot and null labels retain their original output route. Reduced complete sets match under both routes.',recheck=pin(R/'FREE_RECHECK1130.json'),technical_blinding='Solver subprocesses received ciphertext paths and sealed outputs before evaluator grading; answers remained in the controller directory. No ACL/worktree isolation claim or owner-gate blinding credit.'))
    clock('stage4_freezeB_recheck_complete')
if __name__=='__main__':main()
