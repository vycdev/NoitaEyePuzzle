"""Connect checked evidence and add the exact rank-span invariant to the ledger."""
import json
from pathlib import Path

p = Path('data/research-map.json')
d = json.loads(p.read_bytes())
by = {n['id']: n for n in d['nodes']}
for node_id in ['fixed-insertion-rank-graph-calibration', 'fixed-insertion-side-optimizer-calibration']:
    by[node_id]['evidence'].append({'path': 'results/joint_constraints_checkpoint_v1/VERIFICATION.json',
                                  'label': 'Root scalar replay of color certificates and generated rank selections'})
for e in by['fixed-insertion-side-optimizer-calibration']['evidence']:
    if e['path'].endswith('/RANK_AUDIT.json'):
        e['label'] = 'Post-selection rank audit and its separately checked correction'
by['fixed-insertion-eye-forward-side-search']['evidence'].append({
    'path': 'results/insertion_side_search_review_v1/attempt_06/RESULT.json',
    'label': 'Independent reconstruction of all 419 eligible events and all three selections'})
by['fixed-insertion-joint-side-bound']['limits'] += ' The initial 25-node full-size cap is shorter than the 82-variable depth, so it did not provide a useful recovery trial; only the exact tiny comparison establishes additional power.'
novelty = next(n for n in d['nodes'] if any(e['path'] == 'results/dictionary_forward_consistency_v1/RESULT_v3.json' for e in n.get('evidence', [])))
novelty['evidence'].append({'path': 'results/joint_constraints_checkpoint_v1/VERIFICATION.json',
                          'label': 'Root exhaustive replay of all 5,912 available streams'})
node = {
    'id': 'fixed-insertion-rank-span', 'parent': 'fixed-depth-insertion-deck',
    'kind': 'property', 'status': 'observed',
    'title': 'All 83 labels require access to both deck endpoints',
    'description': 'A necessary rank-span condition under one shared reset deck.',
    'entryCondition': 'All 83 labels occur and the same rank key and initial deck are used in every body, with an interior insertion depth.',
    'rule': 'Only positions between the insertion depth and the extreme selectable ranks can move or emit. For 0<k<82, observing every label therefore requires selectable ranks 0 and 82.',
    'observed': 'An exhaustive reachability check covers all 242 nonempty rank menus and insertion depths for deck sizes 2 through 5. Every reachable label set equals the predicted interval. The saved first-eight representation contains all 83 labels, so the endpoint condition applies within this common-reset model.',
    'limits': 'Having both endpoint ranks is necessary but does not guarantee all labels appear in a finite message. Endpoint insertion depths obey a different one-sided condition. Body-specific initial decks or extra header ranks change the premises. This does not require both endpoints among the repeated-event ranks.',
    'next': 'Use first-occurrence ordering and the endpoint requirement together when constructing a complete key. Keep coverage-matched generated controls separate from controls that never emit some cards.',
    'evidence': [
        {'path': 'results/joint_constraints_checkpoint_v1/VERIFICATION.json', 'label': 'Proof statement and 242 exact reachability checks'},
        {'path': 'results/insertion_side_eye_exploration_v1/REPRESENTATION.json', 'label': 'Saved authorized first-eight representation'},
        {'path': 'results/insertion_fullcoverage_side_v1/RESULT.json', 'label': 'Endpoint keys alone gave full coverage in only two of six controls'}
    ]
}
assert node['id'] not in by
d['nodes'].append(node)
p.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
