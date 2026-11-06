"""Sparse whole-puzzle certificates retain feedback dependencies explicitly.

Dropping an observed atom makes that glyph existentially free; the intervening
source, dials and feedback state are still legal. This avoids treating a phase
computed from removed ciphertext as an unconditional core premise.
"""
from pd1143_drive_models import *

def core(d,ct,seconds=10,deadline=None):
    # Opening clocks are independent paid dials for every feedback rule.
    # A contradiction using only these cells needs no assumed later phase.
    import pd1143_models as opening
    trimmed=[row[:49] for row in ct]
    if opening.solve(d,trimmed)['status']=='UNSAT':
        cert=opening.core(d,trimmed);cert.update(direct_opening_core=True,core_size=len(cert['atoms']))
        for deletion in cert['deletions']:
            key=[0]*d['period'];key[cert['phase']]=deletion['phase_offset']
            pt=[[0]*len(row) for row in ct]
            for atom in deletion['witness_atoms']:pt[atom['body']][atom['clock']]=atom['source_rank']
            completed=literal(d,key,pt)
            assert all(completed[a['body']][a['clock']]==a['glyph'] for a in deletion['witness_atoms'])
            deletion.update(complete_key=key,complete_plaintext=pt,complete_ciphertext=completed,literal_full_extension_checked=True)
        return cert
    observed={(b,t) for b,row in enumerate(ct) for t in range(len(row))}
    physical=d|dict(direct_observed=True,sparse_automatic=True)
    def ask(observed,assumptions=False):
        remaining=seconds if deadline is None else min(seconds,deadline-time.monotonic()-2)
        if remaining<=0:return dict(status='UNKNOWN_TIME',complete=False,reason='Stage5shareddeadline')
        adapter=d|dict(sparse_automatic=True) if assumptions else physical
        return cp_solve(adapter,ct,seconds=remaining,observed=observed)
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
        initial=ask(observed,assumptions=True)
        kept={(b,t) for b,t,g in initial.get('assumption_core',[])} if initial['status']=='UNSAT' else observed
    removals=[]
    check=ask(kept)
    if check['status']!='UNSAT':return dict(status='CORE_WALL',initial_core=sorted(kept),check=check)
    if len(kept)>16:
        width=max(1,len(kept)//2)
        while width>=1 and len(kept)>16:
            changed=False;ordered=sorted(kept)
            for first in range(0,len(ordered),width):
                chunk=set(ordered[first:first+width]);trial=kept-chunk
                if not trial:continue
                o=ask(trial)
                if o['status']=='UNSAT':kept=trial;changed=True
            if not changed:width//=2
    for atom in sorted(kept):
        trial=kept-{atom};o=ask(trial)
        if o['status']=='UNSAT':kept=trial;removals.append(dict(atom=atom,removed=True))
        elif o['status']=='SAT':removals.append(dict(atom=atom,removed=False))
        else:return dict(status='CORE_WALL',initial_core=sorted(kept),during_deletion=atom,removals=removals)
    final=ask(kept)
    assert final['status']=='UNSAT'
    deletions=[]
    for atom in sorted(kept):
        o=ask(kept-{atom})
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
