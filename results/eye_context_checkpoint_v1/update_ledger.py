"""Publish this bounded exploratory checkpoint without changing recovery gates."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / 'data/research-map.json'
data = json.loads(path.read_text(encoding='utf-8-sig'))
nodes = {node['id']: node for node in data['nodes']}
new_ids = ['recency-component-moves', 'recency-context-eye-exploration', 'arx-source-review']
assert not any(key in nodes for key in new_ids)
data['updated'] = '2026-10-07'
data['history'].insert(0, {
    'date': '2026-10-07',
    'summary': 'A fixed exploratory search compares English and Finnish on the reused first eight bodies and two shuffled controls. All six cases complete, but none of 180 reported finalists satisfies the proposed recency rule. Complete output inspection and independent scoring provide no verified plaintext; this remains inconclusive. Generated controls validate coordinated moves for consecutive A-B-A constraints, while the four-control exact-recovery gate still fails. Source review classifies the inspected ARX implementation as a stationary byte substitution already covered by the tree, not a new mechanism.'
})
gate = nodes['recency-soft-context-recovery']
assert gate['status'] == 'inconclusive'
gate['revisitWhen'] = ('For a recovery evaluation, a new selection or exploration rule must address the recorded counterexamples and pass a freshly frozen complete-recovery test. Exploratory candidate generation may be recorded separately, but does not change this status or gate.')
gate['next'] += ' The separate Eye exploration is diagnostic only and does not pass this gate.'
gate.setdefault('related', []).append({'id': 'recency-context-eye-exploration', 'label': 'Separate exploratory run; the failed recovery gate is unchanged'})
nodes['recency-homophone-pools']['next'] = ('The latest bounded search supplies no legal text finalist. Keep the model open; the trivial one-pool key remains feasible. Before another search, specify an initialization or coordinated move that reaches useful legal multi-pool keys and a selection rule addressing the known wrong-key counterexamples. Record a fresh recovery test before assessing it.')
nodes['unknown-language-key'].setdefault('related', []).append({'id': 'recency-context-eye-exploration', 'label': 'Longer-context exploration with recency and shuffled controls'})
nodes['mechanism-provenance']['observed'] += ' The October 7 review inspects the published ARX code and confirms a memoryless byte permutation, with no Eye-selected encoding or key; this adds no distinct mechanism.'
nodes['mechanism-provenance'].setdefault('evidence', []).append({'path': 'results/primary_source_leads_v1/report.json', 'label': 'October 7 bounded source review and limits'})
data['nodes'].extend([
    {
        'id': 'recency-component-moves', 'parent': 'recency-homophone-pools',
        'title': 'Consecutive A-B-A equalities permit coordinated moves', 'kind': 'gate', 'status': 'calibration',
        'description': 'A necessary physical equality can define a simultaneous key update without consulting a plaintext answer.',
        'entryCondition': 'Fixed depth-one pools avoid repeating the same ciphertext label within a plaintext class, and a consecutive A-B-A window occurs inside one body.',
        'rule': 'A and B must have the same plaintext value: otherwise the projection of A\'s class contains adjacent A,A. Union only these consecutive-window equalities and consider changing all members together. A longer return gap gives a disjunction and cannot force every interior label into the same class.',
        'observed': 'Root controls check all 29,511 word/map assignments over three labels through length six, including 1,638 legal assignments. Body-reset and longer-gap counterexamples pass. An implemented refinement control escapes a trap where legal single-label changes cannot improve, using one coordinated component change. The five components on the actual reused input match the previous census.',
        'limits': 'These controls establish necessary equalities and implemented move behavior, not full natural-text recovery. Atomic moves need not find a globally legal or correct key, and no claim is made that they solve the earlier Finnish natural-text trap. A documentation addendum corrects the original longer-gap wording.',
        'next': 'Use the separate exploratory result to identify missing search capability. A recovery claim still requires fresh fixed full-text controls and an independently justified selection rule.',
        'evidence': [
            {'path': 'results/eye_context_exploration_v1/COMPONENT_CONTROL_RESULT.json', 'label': 'Independent generated physics and implemented-refinement controls'},
            {'path': 'results/eye_context_exploration_v1/component_controls.py', 'label': 'Control source pinned before actual input'},
            {'path': 'scripts/recency_component_refiner_v1.py', 'label': 'Coordinated and single-label refinement channels'},
            {'path': 'results/recency_component_refiner_v1/DOCUMENTATION_ADDENDUM.json', 'label': 'Longer-gap and recency wording correction'}
        ],
        'related': [{'id': 'recency-context-local-barrier', 'label': 'A different, known-answer local-trap diagnostic'}]
    },
    {
        'id': 'recency-context-eye-exploration', 'parent': 'recency-component-moves',
        'title': 'Six exploratory text searches: no legal finalist or verified reading', 'kind': 'test', 'status': 'inconclusive',
        'description': 'The improved pipeline receives one finite candidate-generation test while its exact-recovery calibration remains failed.',
        'entryCondition': 'The explicit hypothesis is a shared forward numeric-trigram-to-letter key, fixed depth-one homophone pools, memory reset per body, and English or Finnish letters-only content with initial markers omitted.',
        'rule': 'Compare the reused first eight bodies with two seeded within-body shuffles preserving label counts and rejecting adjacent equal labels. For each language and dataset, run the same fixed 12-by-200000 baseline and soft searches, five-step context refinement, and five-step coordinated refinement. Select by the frozen full-body context score and legality; preserve every finalist.',
        'observed': 'All six cases complete within their stage caps and preserve 30 reported candidates each. None of the 180 finalists is physically legal under the proposed recency model. The unconstrained actual English score is -3224.3295 versus shuffled -3364.3736 and -3352.2636; Finnish is -2948.5686 versus -3023.4398 and -3093.6316. Independent full-score and physical checks match. All eight selected bodies in each language are retained and inspected; no complete interpretation is verified.',
        'limits': 'No legal finalist means this finite search failed, not that the model is impossible: the known one-pool map remains legal because no adjacent ciphertext labels repeat. Two shuffled controls are descriptive, not a calibrated p-value. They destroy real repeated prefixes and other order structure; a score advantage need not indicate language. The English and Finnish model scores are not language probabilities or directly comparable evidence. All eight bodies have been repeatedly reused, markers are omitted, no new ninth input is read, and the four-control exact-recovery gate remains FAILED.',
        'next': 'Stop this exact search menu. A new trial needs a specified change that addresses missing useful legal seeds or exploration and the known objective-selection errors, then fresh fixed controls. Keep other cipher, language, historical and non-text routes open; do not tune to isolated output words.',
        'revisitWhen': 'A specified new initialization, coordinated search or selection rule addresses a recorded failure and is evaluated under a fresh frozen protocol; additional seeds or budget alone are insufficient.',
        'evidence': [
            {'path': 'results/eye_context_exploration_v1/STARTED.json', 'label': 'Frozen six-case menu, scope and unchanged failed gate'},
            {'path': 'results/eye_context_checkpoint_v1/SUMMARY_PRE_AUDIT.json', 'label': 'Every case, budget, duration and selection'},
            {'path': 'results/eye_context_checkpoint_v1/REVIEW_RESULT.json', 'label': 'Root confirmation of independent results and whole-output assessment'},
            {'path': 'results/eye_context_audit_v1/REVIEW_RESULT.json', 'label': 'Independent full-score, physical and shuffle audit'},
            {'path': 'results/eye_context_exploration_v1/actual_en/RESULT.json', 'label': 'Complete actual English candidates and eight outputs'},
            {'path': 'results/eye_context_exploration_v1/actual_fi/RESULT.json', 'label': 'Complete actual Finnish candidates and eight outputs'}
        ],
        'related': [
            {'id': 'recency-soft-context-recovery', 'label': 'Four-control exact-recovery gate remains failed'},
            {'id': 'initial-markers', 'label': 'Omitted marker roles remain unresolved'},
            {'id': 'historical-scripts', 'label': 'Other scripts and languages remain open'},
            {'id': 'higher-state', 'label': 'Stateful decoding is a separate route'}
        ]
    },
    {
        'id': 'arx-source-review', 'parent': 'mechanism-provenance',
        'title': 'Published bytewise ARX is already a stationary substitution', 'kind': 'test', 'status': 'deferred',
        'description': 'Classifying a published implementation prevents renaming the same structural hypothesis as a new branch.',
        'entryCondition': 'The inspected rafern implementation is proposed as an Eye-specific generator or a distinct stateful ARX mechanism.',
        'rule': 'Each fixed-key round adds modulo 256, rotates one byte and XORs it; compositions of these permutations remain a unit-local bijection. A distinct Eye hypothesis requires a specified byte encoding and parameter-selection rule.',
        'observed': 'Primary-code inspection finds up to eight rounds with no evolving state. The implementation itself labels the construction substitution-equivalent and a test bench. No Eye-selected encoding or key is supplied, so this review adds no new cipher branch or decoder.',
        'limits': 'This classifies only the inspected implementation, not all ARX ciphers. No Eye test is run. The reviewed URLs address a mutable main branch; no immutable revision was retrieved. Generic repository code is not authenticated evidence of the puzzle author\'s method.',
        'next': 'Do not repeat the same source inspection. Require a changed implementation or independent Eye-facing encoding, key rule or plaintext before defining a finite whole-message test.',
        'revisitWhen': 'New source evidence supplies a materially different state update or an independently specified Eye-facing encoding and parameter selector.',
        'evidence': [{'path': 'results/primary_algorithm_branches_v1/report.json', 'label': 'Primary URLs, code observations, inference and limits'}],
        'related': [{'id': 'stationary', 'label': 'The structural family that already covers this implementation'}]
    }
])
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print('Updated ledger with three scoped nodes; recovery gate unchanged.')
