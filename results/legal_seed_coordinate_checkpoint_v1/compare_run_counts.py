"""Compare named aggregate outputs; never reopen source or hidden inputs."""
from pathlib import Path
import hashlib
import json

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
paths = ['results/recency_run_language_diagnostic_v1/RESULT.json',
         'results/legal_seed_coordinate_checkpoint_v1/RUN_COUNT_REVIEW_RESULT.json']
raw = [(ROOT / p).read_bytes() for p in paths]
producer, reviewer = [json.loads(b) for b in raw]
for r in reviewer['results']:
    p = producer['languages'][r['language'].lower()]
    for a, b in [('normalized_source_length', 'normalized_source_characters'),
                 ('prefix_length', 'training_prefix_characters'),
                 ('prefix_sha256', 'training_prefix_sha256_utf8'),
                 ('window_count', 'window_count'), ('histogram', 'xxx_count_histogram'),
                 ('windows_at_least_five', 'windows_with_at_least_5_xxx'),
                 ('fraction_at_least_five', 'fraction_windows_with_at_least_5_xxx'),
                 ('maximum', 'maximum_xxx_count')]:
        assert r[a] == p[b], (r['language'], a, b)
    all_letters = {v['letter']: v['count'] for v in p['all_window_xxx_occurrences_by_letter']}
    high_letters = {v['letter']: v for v in p['threshold_window_xxx_occurrences_by_letter']}
    assert set(all_letters) == set(r['letter_attribution'])
    for letter, row in r['letter_attribution'].items():
        assert row['sum_over_all_windows'] == all_letters[letter]
        assert row['sum_over_threshold_windows'] == high_letters.get(letter, {}).get('count', 0)
        assert row['threshold_windows_containing_letter'] == high_letters.get(letter, {}).get('threshold_windows_containing_letter', 0)
result = {'status': 'PASS_ALL_AGGREGATES_MATCH',
    'pins': {p: hashlib.sha256(b).hexdigest() for p, b in zip(paths, raw)},
    'compared': 'Both prefix identities, every histogram bin, threshold fractions, maxima and all letter attributions.',
    'incident_scope': 'The independent replay verifies the numerical result; it does not rehabilitate the producer whole-session zero-truth-access claim. Producer INCIDENT.json and SCOPE_ERRATUM.md remain authoritative about that exposure.',
    'interpretation': 'Five forced XXX positions are atypical in these two preselected source prefixes. This motivates checking the premise of ordinary letters-only recency text; it is not a statistical rejection of either language or the broader mechanism.'}
with (OUT / 'RUN_COUNT_COMPARISON.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump(result, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'status': result['status']}))
