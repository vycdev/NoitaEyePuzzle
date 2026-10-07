"""Publish the independently reviewed checkpoint into the existing decision tree."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
def evidence(path, label): return {'path': path, 'label': label}
CHECK = evidence('results/dictionary_anchor_checkpoint_v1/REVIEW_RESULT.json', 'Independent checkpoint review and exact certificates')
NATURAL = evidence('results/dictionary_anchor_checkpoint_v1/NATURAL_REVIEW_RESULT.json', 'Literal witness checks and full-source comparison')

def node(id, parent, kind, status, title, entry, rule, observed, limits, next, refs, revisit=None):
    n = dict(id=id, parent=parent, kind=kind, status=status, title=title,
        description=title, entryCondition=entry, rule=rule, observed=observed,
        limits=limits, next=next, evidence=refs)
    if revisit: n['revisitWhen'] = revisit
    return n

def main():
    review = json.loads((OUT/'REVIEW_RESULT.json').read_text(encoding='utf-8'))
    assert review['status'] == 'PASS_SCOPED_REVIEW' and not review['eye_solution']
    path = ROOT/'data/research-map.json'; data = json.loads(path.read_text(encoding='utf-8'))
    by = {n['id']: n for n in data['nodes']}
    assert 'dynamic-code-dictionary' not in by
    by['stateful']['entryCondition'] = 'The decoder state changes which code indices are available, or what a code means, as a dictionary, register, deck or other state changes.'
    by['stateful']['observed'] += ' A growing-dictionary branch now separates index availability from canonical greedy encoding; narrow tests below reject particular reset and always-growing models.'
    by['variable-units']['observed'] = 'The four fixed Eye source searches all returned UNKNOWN_NODE_CAP at 200,000 nodes without a witness. Constructed controls demonstrate limited solver capability. Two placement refinements pass correctness checks, but full-English recovery remains capped. The anchored refinement reduces the Finnish benchmark by 2,114 nodes (1.29%) while returning the same exact witness.'
    by['variable-unit-fullbody-recovery']['next'] = 'The separate anchored-placement comparison below tests the proposed cheaper alternative. Its English cap persists; require a materially stronger recovery result before returning to Eye data.'
    by['variable-unit-fullbody-recovery']['revisitVia'] = ['variable-unit-anchored-recovery']
    data['nodes'] += [
        node('dynamic-code-dictionary', 'stateful', 'method', 'open',
            'Does a dictionary grow while the message is decoded?',
            'A code becomes available when a deterministic extension rule adds its phrase to the current dictionary.',
            'Specify the initial phrase table, code-label convention, extension timing, reset policy and any maximum-size behavior. Growing availability does not require old code meanings to change.',
            'Index availability and greedy encoder behavior give different necessary conditions. The tests below reject precise variants without identifying plaintext.',
            'These tests do not cover all compression, dictionary coding or byte packing. This branch differs from a fixed one-to-three-character table.',
            'A surviving variant needs a defined control/reset/freeze mechanism with an independent prediction before another test.',
            [CHECK],
        ),
        node('dynamic-dictionary-index-capacity', 'dynamic-code-dictionary', 'gate', 'excluded',
            'Small reset dictionaries fail the shared-index capacity rule',
            'One common injective visible-label-to-index map is used across independently reset bodies; append one entry per code after the first, with zero or one preceding omitted code.',
            'Let U(t) count distinct labels in the union of all body prefixes of depth t. With h preceding codes, m initial entries must satisfy m >= max(1, max_t(U(t)-h-t+1)). Allow the next-index decoder special case.',
            'Independent complete curves agree: forward requires at least 43 initial entries (42 with one preceding code), maximized at depths 35-36; reversing each body requires 57 (56 with one preceding code), maximized at depths 21-23. Only smaller inventories are excluded.',
            'This is sharp for index availability alone. Inventories at or above the threshold are not shown to produce canonical encodings or meaningful text. Different body keys, carry, controls or extension schedules change the model. Peer attempts with a schema error and incorrect body-order reversal are preserved and superseded.',
            'For a canonical greedy encoder, use the stronger adjacent-pair rule in the sibling test. For other variants, first specify why the dictionary and code-label conventions differ.',
            [CHECK, evidence('results/dictionary_capacity_root_v1/ACTUAL_STARTED.json', 'Complete four-case protocol')],
            'The common mapping, independent resets, one-entry growth, input representation or preceding-code count changes for an independently justified reason.'),
        node('canonical-lzw-pair-exclusion', 'dynamic-code-dictionary', 'test', 'excluded',
            'Uninterrupted greedy LZW cannot repeat an adjacent code pair',
            'Each visible label is one code under a fixed injective mapping within the body; the body lies within a greedy LZW stream that always adds the extension after each nonterminal phrase.',
            'No clear, reset, deletion, code reuse or frozen/full dictionary may interrupt the body. A first pair (A,B) inserts phrase(A) plus the first character of phrase(B); a later identical pair would have been consumed as a longer match. Thus every ordered adjacent pair must be unique.',
            'Independent scans agree on all pairs and zero-based positions. Four bodies violate the rule, with seven repeated pair types in total. For example west2 repeats (34,25) at pair starts 25 and 53. Reversing the body preserves a duplicate. This contradiction holds for every initial dictionary size and starting offset under the stated premises.',
            'No exclusion of reset/clear/frozen-table variants, noncanonical decoder-accepted streams, changing label maps, grouped codes or compression generally. The mapping may differ between bodies; the proof needs stability within each body only. Finite controls support the implementations, while the proof supplies the general necessary condition.',
            'Stop this exact encoder model. A surviving dictionary variant must specify its reset, freeze or grouping mechanism before testing its separate prediction.',
            [CHECK, evidence('results/lzw_pair_root_v1/ACTUAL_RESULT.json', 'All seven duplicate-pair certificates'),
                evidence('results/lzw_pair_invariant_design_v1/design.md', 'Proof; the checkpoint explicitly adds the no-freeze premise')],
            'An independently specified control, reset, freeze, label-change or code-grouping rule breaks the stated invariant; merely changing the initial dictionary size does not.'),
        node('variable-unit-anchored-placement', 'variable-units', 'gate', 'calibration',
            'Require the remaining prefix and suffix to fit an anchored span',
            'A partial shared one-to-three-character key already places a middle run at a fixed source span.',
            'All assigned prefix and suffix labels must fit on the correct side of that same span. Unknown occurrences independently occupy one to three characters. Reject a branch only if this relaxed placement is impossible.',
            'The predicate matches 8,192 scalar half comparisons and an independent 17-case menu. The integrated solver agrees with exhaustive existence on 120 tiny generated cases, two fixed cases and a cap check.',
            'Unassigned repeated labels are relaxed independently. Passing the predicate does not supply a complete shared key. The raw half helper assumes valid boundaries; its public wrapper checks them.',
            'Judge practical value using the complete-source benchmark child.',
            [NATURAL, evidence('results/anchored_placement_peer_v1/attempt_06/COMPLETION.json', 'Independent pinned predicate comparison')]),
        node('variable-unit-anchored-recovery', 'variable-unit-anchored-placement', 'test', 'inconclusive',
            'Anchored checks still leave the English benchmark capped',
            'Replace the old nearby-assignment bound with the anchored predicate, retaining the fixed plants, branch order and 200,000-node cap.',
            'Recover exact used keys, all eight texts and spans from both 8,000-character windows, then test each complete pinned book under the fixed 60-second process limit.',
            'Both windows recover exactly. Whole Finnish recovers all 49 used entries and eight spans in 161,377 nodes versus 163,491 baseline: 2,114 fewer (1.29%). Whole English still returns UNKNOWN_NODE_CAP at 200,000. Independent literal reconstruction verifies 24 message witnesses from all three successful cases.',
            'No material full-source recovery gain demonstrated. These are reused public plants; English uses 65 labels and Finnish 49, so unused key entries are not recovered. Single-run timings do not establish stable speedup. No new variable-unit Eye search.',
            'Keep the capped source hypothesis open. Require a new mechanism-specific prediction or a demonstrated recovery improvement before repeating the actual search.',
            [NATURAL, evidence('results/anchored_natural_benchmark_v1/STARTED.json', 'Frozen four-case benchmark')],
            'A new solver or independently justified structural condition demonstrably clears the limiting recovery case under a separately frozen comparison.')
    ]
    summary = 'Independent dictionary tests reject uninterrupted always-growing greedy LZW: four bodies contain seven repeated adjacent pairs. A separate reset/common-index rule sets initial-entry minima 43/42 forward and 57/56 reversed. A corrected peer traversal confirms every curve. The anchored source solver verifies 24 constructed message witnesses but still caps on English; Finnish uses 1.29% fewer nodes. No Eye plaintext or all-nine decoder.'
    data['history'].insert(0, {'date': '2026-10-07', 'summary': summary})
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8', newline='\n')
    readme = ROOT/'README.md'; text = readme.read_text(encoding='utf-8')
    marker = 'The latest [placement-filter checkpoint]'
    assert marker in text
    text = text.replace(marker, '''The latest [dictionary and anchored-search checkpoint](results/dictionary_anchor_checkpoint_v1/REVIEW_RESULT.json)
adds a distinct growing-dictionary branch. Independent checks find seven repeated
adjacent code pairs across four bodies. These contradict greedy LZW when every
nonterminal phrase adds an entry and there is no internal reset, freeze, deletion
or code reuse. The page keeps other dictionary variants open and links the exact
pair positions and proof. A separate shared-index/reset model requires initial
inventories of at least 43/42 entries forward or 57/56 reversed, depending on
whether one preceding code is allowed. Earlier peer implementation failures are
preserved; the corrected checker agrees on every prefix-depth result.

The anchored placement refinement verifies all 24 returned constructed message
witnesses, but full English remains capped at 200,000 nodes. Finnish uses 2,114
fewer nodes (1.29%) with the same exact result. This does not justify another Eye
source search. **The messages remain unsolved.**

The preceding [placement-filter checkpoint]''', 1)
    readme.write_text(text, encoding='utf-8', newline='\n')
    print(json.dumps({'status': 'UPDATED', 'added_nodes': 5, 'total_nodes': len(data['nodes'])}))

if __name__ == '__main__': main()
