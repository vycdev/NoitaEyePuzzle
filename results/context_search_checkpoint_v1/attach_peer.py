"""Confirm the independent post-answer subset check and link accepted reviews."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
PEER = ROOT / 'results/context_trial_audit_v1'
TRIAL = ROOT / 'results/context_search_trial_v1'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


pins = json.loads((PEER / 'FROZEN_CASE03_SUBSET_PINS.json').read_bytes())
assert sha((PEER / pins['source']).read_bytes()) == pins['source_sha256']
for field, name in [('fixture', 'SOLVER_INPUT.json'), ('selection', 'SELECTION.json'),
                    ('truth', 'CONSTRUCTED_TRUTH.json'), ('fi_model', 'fi.ngram.json.gz')]:
    assert sha((TRIAL / name).read_bytes()) == pins[field]
ours = json.loads((OUT / 'LANDSCAPE_RESULT.json').read_bytes())
theirs = json.loads((PEER / 'CASE03_KNOWN_KEY_SUBSETS.json').read_bytes())
assert len(ours['known_answer_subsets']) == len(theirs['all_eight_subsets']) == 8
for a, b in zip(ours['known_answer_subsets'], theirs['all_eight_subsets']):
    assert a['known_true_labels_restored'] == b['restored_labels']
    assert a['violations'] == b['physical_violations']
    assert abs(a['context_score_delta'] - b['gain_vs_selected']) < 1e-8
with (OUT / 'LANDSCAPE_PEER_CONFIRMATION.json').open('x', encoding='utf-8', newline='\n') as handle:
    json.dump({'status': 'PASS', 'subsets': 8, 'all_pins_match': True,
               'peer_result_sha256': sha((PEER / 'CASE03_KNOWN_KEY_SUBSETS.json').read_bytes()),
               'scope': 'The eight known-answer subset scores and legality are independently reproduced. The complete2324neighbor census is root-only. This diagnostic is post-answer, not recovered plaintext.'}, handle, indent=2)
    handle.write('\n')
path = ROOT / 'data/research-map.json'
ledger = json.loads(path.read_bytes())
nodes = {n['id']: n for n in ledger['nodes']}
for name in ['recency-soft-constraint-search', 'recency-soft-context-recovery', 'recency-context-objective-counterexample']:
    nodes[name]['evidence'].append({'path': 'results/context_search_checkpoint_v1/PEER_CONFIRMATION.json',
                                    'label': 'Independent objectives, 59 finalists and 28 recovery rows'})
nodes['recency-context-local-barrier']['evidence'].append({
    'path': 'results/context_search_checkpoint_v1/LANDSCAPE_PEER_CONFIRMATION.json',
    'label': 'Independent verification of all eight post-answer subsets'})
path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print('INDEPENDENT_REVIEWS_LINKED')
