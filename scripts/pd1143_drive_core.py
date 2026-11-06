"""Sparse whole-puzzle certificates retain feedback dependencies explicitly.

Dropping an observed atom makes that glyph existentially free; the intervening
source, dials and feedback state are still legal. This avoids treating a phase
computed from removed ciphertext as an unconditional core premise.
"""
from pd1143_drive_models import *

def core(d,ct,seconds=10):
    observed={(b,t) for b,row in enumerate(ct) for t in range(len(row))}
    physical=d|dict(direct_observed=True)
    if d['source']!='P':
        by=collections.defaultdict(list)
        for phase,allowed,atom in constraints(d,ct):by[phase].append((set(allowed),atom))
        targets=None
        for phase,atoms in by.items():
            def intersection(items):
                domain=set(range(83))
                for allowed,atom in items:domain&=allowed
                return domain
            if intersection(atoms):continue
            kept_atoms=list(atoms)
            for item in atoms:
                trial=[x for x in kept_atoms if x is not item]
                if not intersection(trial):kept_atoms=trial
            targets=[atom for allowed,atom in kept_atoms];break
        if targets is None:return dict(status='CORE_NOT_UNSAT')
        kept={(a['body'],a['clock']) for a in targets}
        for atom in targets:
            b,t=atom['body'],atom['clock']
            if t<49:continue
            start=49 if d['source']=='E' else max(49,t-3)
            kept.update((b,u) for u in range(start,t))
    else:
        initial=cp_solve(d,ct,seconds=seconds,observed=observed)
        kept={(b,t) for b,t,g in initial.get('assumption_core',[])} if initial['status']=='UNSAT' else observed
    removals=[]
    check=cp_solve(physical,ct,seconds=seconds,observed=kept)
    if check['status']!='UNSAT':return dict(status='CORE_WALL',initial_core=sorted(kept),check=check)
    for atom in sorted(kept):
        trial=kept-{atom};o=cp_solve(physical,ct,seconds=seconds,observed=trial)
        if o['status']=='UNSAT':kept=trial;removals.append(dict(atom=atom,removed=True))
        elif o['status']=='SAT':removals.append(dict(atom=atom,removed=False))
        else:return dict(status='CORE_WALL',initial_core=sorted(kept),during_deletion=atom,removals=removals)
    final=cp_solve(physical,ct,seconds=seconds,observed=kept)
    assert final['status']=='UNSAT'
    deletions=[]
    for atom in sorted(kept):
        o=cp_solve(physical,ct,seconds=seconds,observed=kept-{atom})
        if o['status']!='SAT':return dict(status='CORE_WALL',during_final_deletion=atom)
        completed=o['completed_ciphertext'];assert literal(d,o['key'],o['plaintext'])==completed
        assert all(completed[b][t]==ct[b][t] for b,t in kept-{atom})
        assert completed[atom[0]][atom[1]]!=ct[atom[0]][atom[1]]
        deletions.append(dict(deleted=dict(body=atom[0],clock=atom[1],glyph=ct[atom[0]][atom[1]]),key=o['key'],plaintext=o['plaintext'],completed_ciphertext=completed,literal_checked=True))
    return dict(status='CHECKED_DELETION_MINIMAL',atoms=[dict(body=b,clock=t,glyph=ct[b][t]) for b,t in sorted(kept)],core_size=len(kept),deletions=deletions,whole_key_space='83^49',phase_dependencies='Sparse CP-SAT physical model with all omitted glyphs/source symbols existential, full prefix dynamics retained; not fixed-phase contexts.',all_deletion_keys_independently_literal_reencrypt=True)

def software_check():
    clock('stage3_feedback_core_software_before');rows=[]
    for d in [x for x in DESIGNS if x['id'] in ['C_ADJ','E_ECHO']]:
        rr=random.Random(1143290000+d['index']);ct=[[rr.randrange(83) for _ in range(65)]]
        o=solve(d,ct);cp=cp_solve(d|dict(direct_observed=True),ct,seconds=10,observed={(0,t) for t in range(65)})
        assert o['status']==cp['status']=='UNSAT'
        cert=core(d,ct)
        p=G/f'outputs/software_sparse_core_{d["id"]}.json';write(p,cert)
        rows.append(dict(design=d['id'],status='PASS' if cert['status']=='CHECKED_DELETION_MINIMAL' else 'MEASURED_CORE_WALL',certificate=pin(p),core_size=cert.get('core_size'),fully_observed_status_matches_intersections=True))
    write(R/'FEEDBACK_CORE_CONTROLS1143.json',dict(status='PASS' if all(r['status']=='PASS' for r in rows) else 'MEASURED_CORE_WALL',rows=rows,synthetic_only=True,no_unchecked_core_credit=True))
    clock('stage3_feedback_core_software_complete')
if __name__=='__main__':software_check()
