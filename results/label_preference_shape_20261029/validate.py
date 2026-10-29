"""Post-gate validation and compact provenance; never opens Eye input."""
import collections
import json
import runpy
from pathlib import Path
import sys
sys.dont_write_bytecode = True
from run import OUT, GEN, clock, load, pin, save, verify_freeze
from shape import statistic

clock('stage4_before_independent_recount')
protocol = verify_freeze()
assert load('CALIBRATION.json')['pass']
assert not load('POWER.json')['pass']
assert not (OUT/'EYE.json').exists()
runpy.run_path(str(OUT/'recount.py'), run_name='__main__')
assert load('RECOUNT.json')['pass']
clock('stage4_after_independent_recount')

clock('validation_before')
rows = json.loads((GEN/'controls.json').read_text())
preferences = json.loads((GEN/'preference.json').read_text())
train = [x for x in rows if x['split']=='training']
validation = [x for x in rows if x['split']=='validation']
assert not ({r['source_hash'] for r in train} & {r['source_hash'] for r in validation})
assert not ({r['trial'] for r in rows} & {r['trial'] for r in preferences})
assert len({(r['cohort'],r['trial']) for r in rows+preferences}) == len(rows+preferences)
for r in rows+preferences:
    assert sum(r['counts']) == 876 and len(r['counts']) == 83
    assert abs((83*sum(c*c for c in r['counts'])-876**2)/876-r['b']) < 1e-12
for item in protocol['input_pins']:
    assert pin(item['path']) == item
example = [3+(i*i+7*i)%23 for i in range(83)]
baseline = statistic(example)
assert abs(statistic(list(reversed(example)))-baseline) < 1e-10
assert abs(statistic([3*x+11 for x in example])-baseline) < 1e-10
assert statistic([5]*83) == 0
two_level = statistic([2]*42+[20]*41)
assert two_level > 100
strata = {}
for name in sorted({r['cohort'] for r in rows+preferences}):
    group = [r for r in rows+preferences if r['cohort']==name]
    selected = [r for r in group if r['b_matched']]
    strata[name] = {'all_language': dict(collections.Counter(r['language'] for r in group)),
                    'b_matched_language': dict(collections.Counter(r['language'] for r in selected)),
                    'unique_keys': len({r['key_hash'] for r in group}),
                    'b_matched_training': sum(r['split']=='training' for r in selected) if name in {r['cohort'] for r in rows} else None,
                    'b_matched_validation': sum(r['split']=='validation' for r in selected) if name in {r['cohort'] for r in rows} else None}
save('VALIDATION.json', {'pass': True, 'control_packets': len(rows),
     'preference_packets': len(preferences), 'all_83_bin_counts_sum_to_876': True,
     'all_recounted_b_match_saved_values': True,
     'training_validation_source_hash_overlap': 0,
     'control_positive_trial_overlap': 0,
     'input_pins_rechecked': len(protocol['input_pins']),
     'frozen_code_unchanged': True, 'pure_two_level_toy_statistic': two_level,
     'label_permutation_and_positive_affine_invariance': True,
     'Eye_file_read': False, 'Eye_statistic_computed': False,
     'high_label_set_computed': False, 'fresh_plants_generated': 0,
     'strata': strata,
     'limitation': 'Synthetic b matching and this one shape score fail to discriminate; this is no exclusion of preference mechanisms.'})
clock('validation_after')
save('GENERATED_MANIFEST.json', {'files': [pin(p) for p in sorted(GEN.iterdir()) if p.is_file()],
     'regeneration': 'See REPRODUCE.md. Saved input pins are in protocol.json; no fresh random draws.'})
