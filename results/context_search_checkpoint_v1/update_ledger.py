"""Track improved recovery and the two remaining failure mechanisms."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ledger_path = ROOT / 'data/research-map.json'
ledger = json.loads(ledger_path.read_bytes())
nodes = {n['id']: n for n in ledger['nodes']}
assert 'recency-soft-context-recovery' not in nodes
review = json.loads((ROOT / 'results/context_search_checkpoint_v1/REVIEW_RESULT.json').read_bytes())
assert review['status'] == 'PASS_PROGRESS_UNSOLVED'


def ev(path, label):
    return {'path': path, 'label': label}


ledger['history'].insert(0, {'date': '2026-10-06', 'summary':
    'Four fresh constructed targets test soft-constraint annealing and a five-character context model. The combined legal selections recover 909, 914, 902 and 914 of 914 characters: two exact controls, compared with none for the baseline. A wrong legal English key still scores above truth, while the Finnish failure leaves a better true key undiscovered. The full recovery gate remains failed. A separate finite witness proves a proposed rotor difference-only screen cannot discriminate at a 30-symbol codebook. No new Eye-data run or plaintext.'})
nodes['recency-quadgram-objective-failure']['focus'] = False
nodes['recency-quadgram-objective-failure']['next'] = 'The longer-context child trial improves two controls to exact recovery, but its own legal English counterexample shows that likelihood alone still cannot guarantee the true key. Follow the context and candidate-uncertainty gate.'
nodes['recency-quadgram-objective-failure'].setdefault('related', []).append({'id': 'recency-context-objective-counterexample', 'label': 'Longer context improves recovery but still misranks a legal key'})
nodes['recency-greedy-full-text-recovery']['next'] = 'A separate soft-constraint annealer crosses invalid intermediate states and supplies legal maps on all four fresh controls. Combined context refinement recovers two exactly; follow the remaining objective and search failures rather than repeating the greedy split menu.'
nodes['recency-depth-one']['next'] = 'Keep the at-most 24 used-class bound and forced equalities. Soft-constraint search plus longer context now recovers two of four fresh controls exactly, but the remaining objective and search failures still block a new Eye-language trial.'
nodes['clocked-body-offset-pair-gate']['next'] = 'The difference-only child test is also incapable of discrimination: an 11-point support permits every residue difference. A useful next test must preserve shared label coordinates, their bijection and cross-body offset consistency.'

ledger['nodes'].extend([
    {'id': 'recency-soft-constraint-search', 'parent': 'recency-natural-recovery-fixture',
     'kind': 'test', 'status': 'inconclusive',
     'title': 'Soft penalties find legal text candidates on four fresh controls',
     'description': 'The search can cross physically invalid intermediate maps while keeping the best valid candidate separately.',
     'entryCondition': 'The fixed-pool recency model is retained, but search acceptance may temporarily violate it.',
     'rule': 'Use 12 restarts of 200000 proposals per case, temperature 20 to 0.05, and a recency violation penalty increasing from 0 to 20. Select the highest pure text score among legal encountered maps. Compare four fixed English/Finnish controls using the same proposal budget as the baseline.',
     'observed': 'All four corrected runs finish and supply legal candidates. Their selected maps recover 897, 911, 894 and 909 of 914 characters, so none is exact. The baseline recovers 886, 911, 850 and 900; three baseline winners violate recency. Native controls check 729 small maps and 2000 incremental updates.',
     'limits': 'A proposal count comparison does not establish equal runtime or broad performance. The original serializer produced malformed JSON and its wrapper lost raw output; those attempts are invalid and preserved. A separate repaired serializer reruns the fixed seeds, saving raw output before parsing. No Eye input is used.',
     'next': 'Use the combined context trial to separate the benefit of legal initial maps from language selection. A remaining local trap needs coordinated or non-greedy refinement with fresh controls.',
     'revisitWhen': 'A specified move, penalty, or uncertainty rule addresses an identified failure and is frozen before evaluation on new controls.',
     'evidence': [ev('results/context_search_trial_v1/soft_attempt02/SOFT_STARTED.json', 'Frozen repaired-search protocol'),
                  ev('results/context_search_trial_v1/SOFT_FAILURE_RECEIPT.json', 'Original failed attempts and preservation limits'),
                  ev('results/context_search_trial_v1/EVALUATION_RESULT.json', 'Every selected recovery outcome')]},
    {'id': 'recency-soft-context-recovery', 'parent': 'recency-natural-recovery-fixture',
     'kind': 'gate', 'status': 'inconclusive', 'focus': True,
     'title': 'Combined search recovers two of four new controls exactly',
     'description': 'Better exploration and longer language context produce measurable full-text recovery, with two remaining failures.',
     'entryCondition': 'Candidate maps come from the frozen baseline and soft-constraint searches, and language counts use only the first 60% of each reference book.',
     'rule': 'Train an interpolated character model with up to five preceding characters. Take fixed 914-character targets at 70% and 90% of each English/Finnish source. Refine all saved restart maps with at most five steepest one-label changes per channel. Freeze selections before comparing all 914 characters and 83 observed key entries.',
     'observed': 'The baseline solves 0 of 4 exactly. Context refinement from baseline seeds solves 2 exactly and has no legal finalist for the other 2. Adding soft-search seeds gives legal selections with 909, 914, 902 and 914 correct characters and 82, 83, 80 and 83 correct key entries. Exact bodies are 3, 8, 4 and 8 of 8. The full four-case gate fails.',
     'limits': 'These are four constructed targets from two books, with all eight cipher bodies fitted. Corpus regions are disjoint but phrases may repeat. The combined stage was specified after context-only legality diagnostics and before soft results or answers; that adaptive choice is recorded. It uses both searches plus refinement, so it is not equal-cost to baseline. No population success rate or Eye decoding is claimed.',
     'next': 'Address both failures: retain alternatives when a legal wrong key beats truth, and use coordinated exploration where the true key scores higher but local refinement misses it. Freeze new controls before judging further changes.',
     'revisitWhen': 'A new selection or exploration rule addresses these specific counterexamples and passes a freshly fixed complete-recovery test.',
     'evidence': [ev('results/context_search_trial_v1/PREPARE_STARTED.json', 'Fixed new targets, training regions and encoder'),
                  ev('results/context_search_trial_v1/COMBINATION_PLAN.json', 'Recorded adaptive combination before soft results and truth'),
                  ev('results/context_search_trial_v1/SELECTION.json', 'All method selections frozen before answers'),
                  ev('results/context_search_trial_v1/EVALUATION_RESULT.json', 'Complete recovery comparison'),
                  ev('results/context_search_checkpoint_v1/REVIEW_RESULT.json', 'Root verification and limits')],
     'related': [{'id': 'recency-soft-constraint-search', 'label': 'Soft constraints supply legal initial maps'},
                 {'id': 'recency-context-objective-counterexample', 'label': 'Why longer context still cannot select every true key'}]},
    {'id': 'recency-context-objective-counterexample', 'parent': 'recency-soft-context-recovery',
     'kind': 'gate', 'status': 'calibration',
     'title': 'Longer context still prefers one wrong legal key',
     'description': 'The new score fixes two constructed targets but supplies a new explicit selection counterexample.',
     'entryCondition': 'The final candidate is chosen solely by the fixed interpolated character likelihood after physical legality filtering.',
     'rule': 'A wrong physically legal candidate scoring above the true key demonstrates that optimizing this score alone cannot identify the correct key on that control.',
     'observed': 'On the first English target, the selected legal map has one incorrect label affecting five characters and scores 7.4148451928 above the true key. On the first Finnish target, the selected legal map has three incorrect labels affecting twelve characters and scores 7.7064235407 below the true key. These distinguish an objective failure from incomplete exploration.',
     'limits': 'This does not reject contextual language modeling, recency, either language, or other scoring rules. The targets are now known diagnostic data. Raising the unchanged search budget cannot repair the English score ordering.',
     'next': 'Represent ambiguity explicitly and add independently justified language or generator evidence before choosing among close legal keys. Design a coordinated-search test for the Finnish barrier without tuning to these known answers.',
     'evidence': [ev('results/context_search_trial_v1/EVALUATION_RESULT.json', 'True-key and selected-key scores'),
                  ev('scripts/context_rerank_v1.py', 'Frozen context model and refinement rule'),
                  ev('results/context_trial_audit_v1/AUDIT_RESULT_attempt02.json', 'Independent context-only finalist audit')]},
    {'id': 'clocked-offset-difference-limit', 'parent': 'clocked-body-offset-pair-gate',
     'kind': 'gate', 'status': 'deferred',
     'title': 'Pair differences alone cannot reject a small rotor codebook',
     'description': 'An exact finite witness proves that this offset-invariant relaxation loses all discrimination at the target size.',
     'entryCondition': 'Unknown body offsets are eliminated by retaining only repeated-label phase differences, which must lie in Q minus Q modulo 83.',
     'rule': 'To exclude a codebook of at most 30 elements, the necessary pair-difference condition must fail for every such Q.',
     'observed': 'The explicit 11-element set {18,21,26,33,35,41,48,59,60,64,69} has every residue in Q minus Q. Root checks all 83 difference witnesses and a separate simple 14-point construction. Therefore every possible stream passes this relaxation at K <= 30. Twenty independently generated bijective encoder positives verify the necessary-condition derivation.',
     'limits': 'This is a proof about the weakened test, not a feasible key for the full rotor model and not a cipher exclusion. The full model still requires a shared bijective coordinate assignment and consistent offsets. Invalid earlier positive-control bookkeeping is disclosed and does not support this result.',
     'next': 'Keep joint coordinate and offset constraints in any replacement test. Do not spend an Eye-data search on pair-difference support alone.',
     'revisitWhen': 'A bounded test retains additional shared-coordinate or cross-body constraints and demonstrates discrimination on fixed synthetic controls.',
     'evidence': [ev('results/context_search_checkpoint_v1/ROTOR_REVIEW_RESULT.json', 'Independent finite witness and physical controls'),
                  ev('results/offset_multibody_bound_v1/RESULT_attempt02.json', 'Explicit difference witness pairs'),
                  ev('results/offset_multibody_bound_v1/ERRATA.json', 'Preserved producer corrections')]},
])
ledger_path.write_text(json.dumps(ledger, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({'nodes': len(ledger['nodes'])}))
