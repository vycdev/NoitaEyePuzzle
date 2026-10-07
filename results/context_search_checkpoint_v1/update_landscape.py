"""Add the post-answer local-neighborhood diagnosis without changing trials."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / 'data/research-map.json'
ledger = json.loads(path.read_bytes())
nodes = {n['id']: n for n in ledger['nodes']}
diagnostic = json.loads((ROOT / 'results/context_search_checkpoint_v1/LANDSCAPE_RESULT.json').read_bytes())
assert diagnostic['complete_single_label_menu'] == 2324
assert diagnostic['legal_neighbors'] == 115
assert diagnostic['strictly_improving_legal_neighbors_at_1e_8'] == 0
assert 'recency-context-local-barrier' not in nodes
row = next(r for r in diagnostic['known_answer_subsets'] if r['known_true_labels_restored'] == [29, 78])
assert row['violations'] == 0
advantage = row['context_score_delta'] - diagnostic['true_key_score_gain']
assert advantage > 4.2
counter = nodes['recency-context-objective-counterexample']
counter['title'] = 'Longer context still prefers wrong legal keys'
counter['observed'] = ('The selected English key has one incorrect label affecting five characters and scores 7.4148451928 above truth. '
    'The selected Finnish key has three wrong labels and initially scores 7.7064235407 below truth. A separate post-answer diagnostic repairs two of those labels, producing a legal key that still has one wrong label and scores 4.2196707899 above truth. Both unfinished controls therefore expose objective counterexamples; the Finnish selection also exposes a local search barrier.')
counter['limits'] = ('The Finnish two-label counterexample was constructed using already known answers; it is a score diagnosis, not unknown-key recovery. '
    'Neither result rejects contextual language modeling, recency, either language, or other objectives. The targets are now known diagnostic data. More optimization of this unchanged score cannot make the true keys outrank these legal wrong keys.')
counter['evidence'].append({'path': 'results/context_search_checkpoint_v1/LANDSCAPE_RESULT.json',
                            'label': 'Post-answer neighborhood and legal counterexample'})
nodes['recency-soft-context-recovery']['next'] = ('Both remaining controls have legal wrong maps above truth. The Finnish selection is also a strict one-label local maximum. '
    'Develop an explicit ambiguity/selection rule and coordinated exploration, then freeze new controls before judging further changes.')
ledger['history'][0]['summary'] += (' A post-answer census of all 2324 single-label replacements verifies the Finnish local trap. '
    'A known-answer two-label diagnostic escapes it but supplies a second wrong-key likelihood counterexample; it does not change the two-of-four recovery result.')
ledger['nodes'].append({
    'id': 'recency-context-local-barrier', 'parent': 'recency-soft-context-recovery',
    'kind': 'gate', 'status': 'calibration',
    'title': 'A complete one-label neighborhood confirms a local trap',
    'description': 'The Finnish control separates a search barrier from the language score problem.',
    'entryCondition': 'Refinement starts from the frozen combined Finnish case 03 key and requires every accepted single-label change to be legal and score-improving.',
    'rule': 'Enumerate every one of the 83 times 28 alternative assignments under the fixed character model. A legal higher-scoring key beyond a neighborhood with no improving legal move proves this local strategy can stop too early.',
    'observed': 'Exactly 115 of 2324 one-label replacements are legal, and all score lower; the best loses 0.2970198208. The true key is legal and gains 7.7064235407. Restoring the already known true values at labels 29 and 78 together is legal and gains 11.9260943306, showing a coordinated escape. That map is still wrong and exceeds the true-key score by 4.2196707899.',
    'limits': 'This is post-answer analysis of one fixed constructed selection, not a solver that discovers the two labels, a new recovery result, or an Eye-data claim. Numerical margins are well above the 1e-8 comparison tolerance. It does not characterize every multi-label neighbor.',
    'next': 'Design coordinated or non-greedy moves that can discover escape candidates without known answers, while separately addressing the objective counterexamples. Validate both on fresh controls.',
    'evidence': [{'path': 'results/context_search_checkpoint_v1/LANDSCAPE_STARTED.json', 'label': 'Post-answer diagnostic menu and disclosure'},
                 {'path': 'results/context_search_checkpoint_v1/LANDSCAPE_RESULT.json', 'label': 'Complete neighborhood and known-answer subset scores'}],
    'related': [{'id': 'recency-context-objective-counterexample', 'label': 'Escaping the trap still leaves a text-selection error'}],
})
path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({'nodes': len(ledger['nodes']), 'finnish_wrong_key_score_advantage': advantage}))
