"""Manifest and handoff writer; no shared-ledger edits."""
from common_380 import *
import summarize_380 as S

def main():
    clock('before closeout pin and manifest checks')
    # Authenticate the producer's own factory inputs as well as its external closure.
    oldseal=read(OLD/'STUDY_SEAL.json')
    used={'encoders.cjs','source.cjs','tc109.cjs','block_null.cjs'};checked=[]
    for z in oldseal['pins']:
        if Path(z['path']).name in used and '/marathon22_s2_late_returns_20261030/' in z['path']:
            p=Path(z['path'].replace('/NoitaEyePuzzle-lane3/','/NoitaEyePuzzle-lane2/'));a=pin(p)
            assert all(a[k]==z[k] for k in ('bytes','sha256'))
            checked.append(a)
    assert len(checked)==4
    for z in read(OUT/'INPUTS.json')['source_closure']:
        a=pin(z['path'].replace('/NoitaEyePuzzle-lane3/','/NoitaEyePuzzle-lane2/'))
        assert all(a[k]==z[k] for k in ('bytes','sha256'))
    for z in read(OUT/'INPUTS.json')['saved']:assert pin(z['path'])==z
    save('PRESERVATION.json',dict(status='PASS',factory_inputs=checked,all_frozen_source_dependency_and_saved_packet_pins_unchanged=True))
    manifest=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():
            z=pin(p);z['path']=str(p.relative_to(ROOT));manifest.append(z)
    save('GENERATED_MANIFEST.json',dict(files=manifest,regeneration='See REPRODUCE.md; source/key namespace and main seeds are unchanged370. New380 pilot/main namespaces were not consumed.'))
    a=read(OUT/'ANATOMY.json');t=read(OUT/'TOY.json');g=read(OUT/'GEOMETRIC_TOYS.json')
    handoff=f'''LF4's sixth-floor deficit is insufficient distinct-label support, with zero conflicts: all 14 LF4-only joint failures fail that floor, and 12 fail it alone. Exact geometric passage maps must compose on their closing overlap, so the requested conflict-tag gate has no defined denominator and the run stops DIFFUSE without reader variants or fresh pilot/main draws.

|Step / Tier|Status|Idea and exact scope|Evidence|Limits / next|Report|
|---|---|---|---|---|---|
|380 / Tier1|DIFFUSE — premise corrected|Exact LF4/K0 triangle-floor anatomy, unchanged step370 32-group factory replay, conditional covariance and overlap-composition theorem|128 packet records byte-identical and 128 scores field-exact;65,728 independently decoded/re-encrypted original characters;14/14 LF4-only failures have triangle deficit,12/14 solely;0 conflicts across 23,632 geometric triangles;9,659,100 toy triple/word checks and{g['alignments']:,} shifted-subinterval alignments pass; LF4/K0 joint 4/32 versus 17/32, E8 .234286 versus .468027, S2 47.5 versus 78|No dominant conflict tag/share; all inherited null-triangle supports preserved; explicit Stage1 stop rule blocks reader/pilot/main, not missing implementation. Synthetic saved cohort, no Eye or recovery credit. NEXT: supplied-state history-only/exclusion-only counterfactuals on K0 triangle witnesses.|[Report](../LF_READER_TRIANGLE_FLOOR_20261030.md)|
'''
    (ROOT/'notes/pending/step380_IDEAS_ROWS.md').write_text(handoff)
    assert S.render()==(ROOT/'notes/LF_READER_TRIANGLE_FLOOR_20261030.md').read_text()
    clock('closeout scientific artifacts checkpoint')

if __name__=='__main__':main()
