"""Written finite-menu request and fixed-phase structural certificate only."""
from pp1191_common import *
from pp1191_prefilter import public_reset_prefilter
if __name__=='__main__':
 gate=read(R/'OWNER_GATE1191.json')
 if gate['status']=='PASS' and gate.get('rung')=='C12':
  assert read(R/'FREEZE1191.json')['before_Eye_bytes'];ip=G/'inputs/eye1191.json';assert pin(ip)==read(R/'EYE_CONTROL_INPUT_SEAL1191.json')['eye'];ct=read(ip)['ct'];labels={};anonymous=[]
  for row in ct:
   g=row[0]
   if g not in labels:labels[g]=len(labels)
   anonymous.append([labels[g]]+[-1]*11)
  certificate=public_reset_prefilter(anonymous,ct);assert certificate['pass_prefilter']
  write(R/'CRIB_MENU_REQUEST_DRAFT1191.json',dict(status='Written agent-only task draft; no guessed crib solver run or message sent.',rung='C12',draft='Construct a finite provenance-backed menu of nine normalized12letter openings. Fix the complete menu and budget before case generation. Require every entry to pass the public-phase naming prefilter, then blind-test the whole menu on fresh plants and matched parent nulls before any future Eye run. Do not choose a crib from Eye language scores.',public_phase_rule='All pre-reset cell0 charts coincide and are injective: proposed first letters must have exactly the same equality partition as the first glyphs. Cell49 may be filtered only if explicitly supplied by a later menu; it is absent from a12letter opening. No fixed phase is assumed at cells1..11.',anonymous_partition=anonymous,anonymous_scope='Indices denote anonymous distinct classes, not proposed plaintext letters. The representative certificate proves only that the required equality partition can satisfy injective naming.',prefilter_certificate=certificate,prefilter_code=pin(ROOT/'scripts/pp1191_prefilter.py'),prefilter_controls=pin(R/'PREFILTER1191.json'),no_guessed_crib_Eye_run=True))
  (ROOT/'notes/PHASEPROP_C12_MENU_DRAFT_20261108.md').write_text('''# Agent-only C12 menu request draft

Build a finite list of provenance-backed nine-body openings, twelve normalized letters per body. Freeze every entry, source, budget, plant/null prior and success rule before testing the menu on fresh synthetic packets. The current C12 gate does not authorize selecting a guessed crib from an Eye language score.

Every entry must pass the public-phase prefilter first. At cell 0 all nine charts coincide and are injective, so proposed first letters must have exactly the same equality partition as the observed first glyphs. A twelve-letter menu does not supply cell 49; do not invent its letter or treat the intervening text-dependent clock as static. If a later menu explicitly supplies cell 49, include its public reset/chart channel.

The compact JSON request stores an anonymous-class representative that passes the cell-0 prefilter. Its indices are variable names, not a plaintext proposal. No guessed-crib Eye solver call was made. Only after a newly frozen whole-menu recovery and matched-null check may another orchestrator task consider the qualified menu.
''')
