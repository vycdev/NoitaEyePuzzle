"""Reproduce the documented construction-only repair; run before V2 draws.

Original sealed files are retained byte-for-byte. Never run this to regrade a
completed suite: the replacement identifiers are explicitly disjoint.
"""
from common import *

clock('before_control_sampler_repair_freeze')
assert json.loads((ROOT / 'CALIBRATION_CONSTRUCTION_FAILURE.json').read_text())['fresh_cases_completed'] == 0
source = (ROOT / 'calibrate.py').read_text()
source = source.replace("ROOT / 'PROTOCOL.json'", "ROOT / 'PROTOCOL_V2.json'")
source = source.replace("ROOT / 'PROTOCOL_SEAL.json'", "ROOT / 'PROTOCOL_V2_SEAL.json'")
source = source.replace('tag = 157000000 + case', 'tag = 157000100 + case')
source = source.replace('for prefix in [1, 2, 4, 6]:', 'for prefix in [1, 1, 2, 2]:')
source = source.replace('Sixteen prefix-matched legal alternatives, four at each fixed t.',
                        'Sixteen prefix-matched legal alternatives, eight at each fixed t=1,2.')
(ROOT / 'calibrate_v2.py').write_text(source)
protocol = json.loads((ROOT / 'PROTOCOL.json').read_text())
protocol['amendment'] = {
    'reason': 'Control construction exhausted on case157000000 before any full calibration case completed: no legal one-factor physical alternative matching all six output-prefix letters in20000 attempts.',
    'preserved_original_protocol_sha256': digest(ROOT / 'PROTOCOL.json'),
    'source_objective_unchanged': True, 'search_success_threshold_rules_unchanged': True,
    'excluded_development_case': 157000000, 'replacement_suite_fresh': True}
protocol['stage1']['ids'] = [157000100 + i for i in range(8)]
protocol['stage1']['prefix_controls'] = '16 legal physical alternatives: eight each matching encryption of all true body prefixes at t=1,2; corrupt1,2,3,4 distinct transposition-factor table entries, twice per t. Prefix matching is a calibration-only oracle. All other control and score rules unchanged.'
save('PROTOCOL_V2.json', protocol)
names = ['common.py', 'objective.py', 'calibrate.py', 'calibrate_v2.py', 'search.py',
         'recover.py', 'validate.py', 'freeze.py', 'precheck.py']
save('PROTOCOL_V2_SEAL.json', {
    'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'sha256': digest(ROOT / 'PROTOCOL_V2.json'),
    'implementation': [{'path': name, 'sha256': digest(ROOT / name), 'bytes': (ROOT / name).stat().st_size} for name in names],
    'fresh_replacement_draws_before_seal': 0,
    'checkpoint': clock('corrected_control_protocol_frozen_checkpoint')})
