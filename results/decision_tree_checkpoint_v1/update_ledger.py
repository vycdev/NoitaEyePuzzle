"""Record independently reviewed branch gates in the maintained decision tree."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
path = ROOT / 'data/research-map.json'
data = json.loads(path.read_text(encoding='utf-8'))
by_id = {node['id']: node for node in data['nodes']}
assert 'recency-homophone-pools' not in by_id, 'do not replay ledger mutation'
review = 'results/decision_tree_checkpoint_v1/REVIEW_RESULT.json'


def evidence(path, label):
    return {'path': path, 'label': label}


by_id['moving-hold']['entryCondition'] = 'A distinguished hold moves through one common base-permutation orbit with at most 34 plaintext coordinates.'
by_id['moving-hold']['revisitWhen'] = 'A proposed variant uses at least 35 coordinates or changes the common orbit, hold, or reset premise. The completed at-most-34 case remains closed.'
by_id['cycle82-hold']['entryCondition'] = 'The fixed-hold base permutation is one 82-cycle and the shared support has at most 35 positions.'
by_id['cycle82-hold']['revisitWhen'] = 'A proposed variant uses at least 36 positions or changes the cycle partition, reset, or hold rule. The completed at-most-35 case remains closed.'
by_id['aba-return']['entryCondition'] = 'The operator is one of the seven fixed shuffles tested by the A-B-A return condition.'
by_id['hidden-wheel-local-controls']['entryCondition'] = 'The fixed step set {0,33,...,58} is being checked against triangle and mutual-edge controls.'
by_id['hold-support-at-most-19']['revisitVia'] = ['hold-support-at-most-24']
by_id['hold-support-at-most-23']['revisitVia'] = ['hold-support-at-most-24']
by_id['body-local-fractionation-small-codebook']['revisitVia'] = ['leading-short-block-framing']

data['nodes'].extend([
    {
        'id': 'recency-homophone-pools', 'parent': 'single-character',
        'title': 'Avoid recently used symbols within each homophone pool',
        'kind': 'method', 'status': 'open', 'focus': True,
        'description': 'A separate selection rule allows reuse before every pool member has been consumed, provided recently emitted pool symbols are avoided.',
        'entryCondition': 'Each character has a fixed disjoint symbol pool, and the encoder avoids its last r emitted pool symbols.',
        'rule': 'At every occurrence of a plaintext class, emit one member of its fixed pool absent from the last r outputs of that pool. The same r applies to all classes; there are no internal resets or hidden skipped emissions.',
        'observed': 'Synthetic proof checks separate r=1 from r>=2. A repeated label with d intervening ciphertext events contradicts every partition when d<r. For r=1, A-B-A forces A and B into the same pool.',
        'limits': 'This checkpoint has no new Eye-data census. An arbitrary one-pool encoder can emit any sequence without adjacent repeats at r=1; that existence statement does not decode meaningful text. Per-pool memory sizes, resets, skipped outputs and changing membership are different models.',
        'next': 'Freeze a within-body return-gap and A-B-A census, then independently replay its witnesses. If r=1 survives, test the forced plaintext equalities against a declared content model; a small-pool count alone cannot reject it.',
        'evidence': [evidence('results/recency_selection_design_v1/attempt_02/PROOF.md', 'Return-gap theorem and the one-pool limitation'), evidence(review, 'Independent synthetic review; no Eye input')],
        'related': [{'id': 'shuffled-homophone-pools', 'label': 'Compare sampling without replacement'}, {'id': 'cyclic-homophone-pools', 'label': 'Compare fixed cyclic selection'}]
    },
    {
        'id': 'recency-pool-controls', 'parent': 'recency-homophone-pools',
        'title': 'Check the return-gap theorem before an actual census',
        'kind': 'gate', 'status': 'calibration',
        'description': 'Exhaustive tiny-alphabet controls check per-pool memory directly and expose the weak r=1 case.',
        'entryCondition': 'The proposed last-r selection rule needs a validated partition-independent return constraint.',
        'rule': 'Project each word onto every pool of a proposed partition and reject a symbol found in the preceding r projected outputs. Compare this with explicit per-pool memory simulation.',
        'observed': 'Producer controls include 41,985 return-gap partition checks, 12 legal A-B-A partition checks and 381 one-pool checks. The root independently compared projection with memory simulation on all three-symbol words of lengths 0..7, all five partitions and r=1..3: 49,200 comparisons pass.',
        'limits': 'Synthetic controls only. The original recency STARTED record pins notes but not its own control source; the root review separately pins and checks that source after the result. No new actual-data exclusion follows.',
        'next': 'Use these controls for a fresh frozen actual census; preserve body boundaries and state exactly whether resets between bodies are allowed.',
        'evidence': [evidence('results/recency_selection_design_v1/attempt_02/CONTROL_RECEIPT.json', 'Producer synthetic controls'), evidence(review, 'Independent memory-oracle comparison')]
    },
    {
        'id': 'leading-short-block-framing', 'parent': 'coordinates',
        'title': 'Begin with a short coordinate block, then repeat a fixed width',
        'kind': 'gate', 'status': 'calibration', 'focus': True,
        'description': 'This changes the aligned-boundary premise by allowing each body a separately serialized short first block.',
        'entryCondition': 'A body can start with q tokens serialized as three q-digit rows before full B-token blocks.',
        'rule': 'Per body, permute input-trigram digit slots, optionally reverse the complete digit stream once, then deinterleave blocks. Choose B=1..n and q=0..B-1: q=0 starts aligned, q>0 creates an initial q-token block, then B-token blocks and an actual-width tail.',
        'observed': 'The first support scanner reversed twice and its attempt05 minima are invalid. Corrected attempt06 compares all 1,056 candidate vectors with a scalar oracle. The root independently checks 18,480 inverse-encoder round trips plus 84 cases containing all 125 triples. Corrected controls pass; the 639,132-setting actual menu has not been run.',
        'limits': 'This is a leading short block, not a cut through an already serialized block. It does not allow arbitrary later block widths or within-body slot changes. Old plant/null support minima from attempt05 must not be cited. Transformation controls do not validate language recovery or establish Eye support bounds.',
        'next': 'Freeze a scanner using the corrected candidate, then compare every setting and full decoded vector independently. A per-body minimum above K would exclude a shared injective K-codeword book in this exact model; passing is necessary only.',
        'evidence': [evidence('results/variable_framing_design_v1/attempt_06/result.json', 'Corrected candidate and explicit reversal witness'), evidence(review, 'Independent inverse-encoder controls'), evidence('results/variable_framing_design_v1/attempt_05/COMPLETION.json', 'Preserved earlier receipt: invalid as support-menu evidence')],
        'related': [{'id': 'body-local-fractionation-small-codebook', 'label': 'Completed aligned-boundary screen: a different premise'}, {'id': 'arbitrary-transposition', 'label': 'Other specified framings remain open'}]
    },
    {
        'id': 'aki-body-reset-natural-gate', 'parent': 'aki-25cell-reset-reduction',
        'title': 'Natural-text controls must exercise the key they claim to recover',
        'kind': 'gate', 'status': 'deferred',
        'description': 'The two fixed natural-text targets cannot supply full 25-identity coverage under any bijective reset. This blocks this control design, not the register family.',
        'entryCondition': 'A proposed per-body reset recovery experiment requires known-key natural-text controls covering all 25 register identities.',
        'rule': 'Use the pinned English and Finnish alphabets, take exactly 914 normalized characters after the first 80% of each source, and split into the eight recorded body lengths. Under a bijection, distinct plaintext characters equal the distinct register identities used in that body.',
        'observed': 'Independent public-target reconstruction finds 22 distinct English characters and 19 Finnish overall; individual bodies have 18..21 and 16..18 respectively. Thus neither fixed target can meet the 25-identity gate. The bounded encoder reports completed paths, but its replay and value-saving branch did not execute for these below-25 outcomes.',
        'limits': 'No Eye input or unknown-key recovery was performed. No complete encoder replay is claimed. Other windows, partial-key objectives, repeated reset characters and other machines are not excluded. The pinned Finnish alphabet is valid; a new PowerShell literal was corrupted in an earlier failed attempt.',
        'next': 'Define a justified calibration objective before another encoder search: either recover exactly the observable part of a bijective key, or construct a declared full-coverage target. Check target coverage before spending search time.',
        'revisitWhen': 'A frozen control design demonstrates the identity coverage required by its key-recovery objective, or explicitly validates recovery only of observable identities.',
        'evidence': [evidence('results/register_reset_design_v1/attempt_05/result.json', 'Bounded encoder report and target supports'), evidence('results/register_reset_design_v1/attempt_05/REPORTING_ADDENDUM.json', 'Correction: literal replay did not execute'), evidence(review, 'Independent exact-target support verification')],
        'related': [{'id': 'aki-repeated-reset-calibration', 'label': 'Repeated reset characters change the bijection premise'}, {'id': 'aki-shared-reset-language-trial', 'label': 'Earlier shared-reset heuristic trial remains inconclusive'}]
    }
])
data['history'].insert(0, {'date': '2026-10-06', 'summary': 'Every non-root branch now has a specific entry condition. Excluded, deferred and inconclusive tests state what must change before revisiting them. Three parallel lanes add reviewed controls for recent-symbol avoidance, corrected short-first-block framing, and a failed full-coverage natural-text reset gate. No new Eye-data exclusion or plaintext is claimed.'})
path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
print(json.dumps({'nodes': len(data['nodes']), 'entry_conditions': sum(bool(n.get('entryCondition')) for n in data['nodes']), 'revisit_gates': sum(bool(n.get('revisitWhen')) for n in data['nodes'])}))
