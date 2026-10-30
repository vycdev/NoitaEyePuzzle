from common737 import *
import stage2_737 as T

clock('stage2_pre_menu_replay_before')
checkseal('PRE_TOY_SEAL.json')
names=['PRIMITIVE_CONTROLS.json','PRIME_CENSUS.json','COVARIANCE.json','NO_DOUBLE_WITNESSES.json','MASK_CONSTRUCTIONS.json','NATIVE_GAP_FORMULAE.json']
before={n:pin(D/n) for n in names};values={n:load(D/n) for n in names}
T.controls();T.census();T.covariance();T.no_double_witnesses();T.masks();T.native_spectra()
for n in names:
    assert load(D/n)==values[n] and pin(D/n)==before[n],n
checkseal('PRE_TOY_SEAL.json')
save('MECHANICAL_REPLAY.json',dict(status='PASS',compared=before,canonical_JSON_identical=True,bytes_identical=True,all_mechanical_checks_reexecuted=True,scientific_values_changed=0,provenance_correction='PROVENANCE_CORRECTION.md: DESCENT architecture is an extension, not an exact prior alias; primary gap kill unchanged.',logic_corrections_charged=1,source_blocks=0))
clock('stage2_pre_menu_replay_checkpoint')
