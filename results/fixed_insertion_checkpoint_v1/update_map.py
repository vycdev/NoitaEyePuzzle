"""Publish the verified checkpoint into the maintained decision map."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
report = json.loads((Path(__file__).parent / 'RESULT.json').read_text(encoding='utf-8'))
assert report['status'] == 'PASS_INDEPENDENT_CERTIFICATE_REPLAY'
path = ROOT / 'data/research-map.json'
data = json.loads(path.read_text(encoding='utf-8'))
by_id = {n['id']: n for n in data['nodes']}
parent = by_id['fixed-depth-insertion-deck']
parent['observed'] = 'The exact side-bit reduction supports complete known-plaintext recovery on 28 constructed controls. A screen comparing source excerpts against the first three Eye bodies excludes all 18,318 candidate triples from the pinned Gutenberg 45046 archive under four normalizations. This leaves the broader mechanism open; no Eye plaintext or key has been recovered.'
parent['next'] = 'Use the calibrated constraints to design a finite unknown-content test or an independently motivated candidate source. Do not repeat the closed Finnish 45046 menu.'
node = by_id['fixed-insertion-known-plaintext-recovery']
node['title'] = 'Complete known-plaintext witnesses: 28 constructed controls'
node['description'] = 'Recover a complete rank key and initial deck from supplied plaintext, including off-center and endpoint insertion depths.'
node['observed'] = 'The original eight controls and 20 prospective controls all yield complete witnesses. The new menu covers 7-card insertion depths 0, 1, 5, 6 and 83-card depths 0, 1, 20, 62, 81, 82, each with and without the insertion rank in the plaintext key. Independent adjacent-swap decoding and reencryption verify 22,236 events per solver version across all 28 cases.'
node['limits'] = 'Known plaintext is supplied; unknown text has not been recovered. The original eight targets were reused during implementation repairs. The new 20 cases were frozen before generation, but remain constructed controls. Unobserved initial deck order may not be unique. This is not Eye compatibility.'
node['next'] = 'Keep complete literal reencryption as the acceptance gate for any candidate. Use the separate rejection controls and scoped source result below when deciding the next experiment.'
node['evidence'] += [
    {'path': 'results/fixed_insertion_generalization_v1/RESULT.json', 'label': '20 prospective endpoint and off-center controls'},
    {'path': 'results/fixed_insertion_exact_v2/RESULT.json', 'label': 'Independent decoding of all 28 controls and cap/schema checks'}]
new_nodes = [
    {
        'id': 'fixed-insertion-exact-rejection', 'parent': 'fixed-insertion-side-bits',
        'kind': 'gate', 'status': 'calibration',
        'title': 'Check rejection against every tiny candidate',
        'description': 'A solver must retain real solutions and reject impossible candidates without mistaking a search cap for proof.',
        'entryCondition': 'Candidate plaintext is supplied under a common reset, common first character/output, and injective stationary character-to-rank map.',
        'rule': 'Exhaust the modular sign assignments and symbolic first-occurrence rank bindings. Return EXCLUDED only after complete exhaustion; return UNKNOWN at a nullity or node cap. A MATCH requires literal reencryption of every body.',
        'observed': 'Independent exhaustive oracles agree on 17,149 candidate cases: 441 two-card cases and 16,708 three/four-card cases, with 529 MATCH and 16,620 EXCLUDED. Every positive witness is replayed. An earlier version falsely rejected tuple inputs because replay compared lists with tuples; that failed run is preserved and the repaired version normalizes input sequences.',
        'limits': 'Finite oracle coverage and a source-level proof review support the declared solver. They do not establish that the Eye cipher uses this operation, nor do they solve unknown text. The N2-4 menus are not every possible large instance.',
        'next': 'Use the repaired solver only within its validated schema; independently replay any claimed Eye key.',
        'evidence': [
            {'path': 'results/fixed_insertion_oracle_v2/RECEIPT.json', 'label': '16,708 exact oracle verdicts'},
            {'path': 'results/fixed_insertion_exact_v2/RESULT.json', 'label': '441 additional oracle cases and28 positive replays'},
            {'path': 'results/fixed_insertion_exact_review_v1/PROOF_CHECKLIST.md', 'label': 'Review of completeness and exclusion logic'},
            {'path': 'results/fixed_insertion_exact_v1/FAILURE.json', 'label': 'Preserved failed version and precise correction'}]
    },
    {
        'id': 'fixed-insertion-finnish-45046', 'parent': 'fixed-depth-insertion-deck',
        'kind': 'test', 'status': 'excluded',
        'title': 'One Finnish archive: all 18,318 candidate triples fail',
        'description': 'Test every contiguous first-trio excerpt in the pinned whole Gutenberg 45046 archive, including its paratext, under four declared text normalizations.',
        'entryCondition': 'Forward marker-omitted E1/W1/E2 are exact-length excerpts from this source, encrypted by one 83-card fixed-insertion deck with a common reset and one injective character-to-rank key.',
        'rule': 'Candidate excerpts must share 24 initial characters and diverge pairwise at index 24. Every equal candidate character at eligible repeated-output events must have equal affine rank. The centered side signs must remain nonzero modulo 3.',
        'observed': 'Independent complete offset enumeration gives 4,056 Finnish-letter, 5,064 Finnish-space, 4,086 folded-letter and 5,112 folded-space triples. All fail. An independent scalar eliminator supplies 10,175 row-combination certificates, each forcing one side coordinate to zero modulo 3. Root directly multiplies every certificate and verifies coverage of all 18,318 triples.',
        'limits': 'This closes only the pinned edition, four normalizations, forward scalar framing, three exact body lengths, and stated common-reset injective-rank model. The first eight input bodies have been reused extensively; only the first three are used here and no ninth was read. No source identification, generic Finnish exclusion, or broader mechanism exclusion follows.',
        'next': 'Leave this exact source menu closed. Choose a separately motivated text or a new content-independent constraint; a changed frame or mechanism needs its own explicit protocol.',
        'revisitWhen': 'A concrete different edition, normalization, framing, reset policy, or mechanism changes a declared assumption, or an independently demonstrated certificate error invalidates the result.',
        'evidence': [
            {'path': 'results/fixed_insertion_checkpoint_v1/RESULT.json', 'label': 'Independent multiplication of every rejection certificate'},
            {'path': 'results/fixed_insertion_finnish_screen_v2/STARTED.json', 'label': 'Frozen hypothesis, input hash and finite menu'},
            {'path': 'results/fixed_insertion_finnish_screen_v2/RESULT.json', 'label': 'Complete four-policy result'},
            {'path': 'results/fixed_insertion_finnish_certificate_v1/attempt_04/RESULT.json', 'label': 'Independent scalar certificate construction'},
            {'path': 'results/fixed_insertion_source_pool_v1/SUMMARY.json', 'label': 'Source-only candidate pool and normalization hashes'},
            {'path': 'results/fixed_insertion_source_design_v1/ERRATUM.json', 'label': 'Withdrawn unsafe equality claim; corrected protocol retained'}]
    }
]
assert not any(n['id'] in by_id for n in new_nodes)
data['nodes'].extend(new_nodes)
data['history'].insert(0, {'date': '2026-10-07', 'summary': 'A new finite source test closes all 18,318 first-trio excerpt triples in one Finnish archive under four normalizations and the fixed-insertion model. Independent row-combination certificates cover every case. The known-plaintext solver now has28 complete constructed controls and 17,149 exact tiny-oracle comparisons; a tuple/list replay bug was caught and repaired before the actual test. No Eye plaintext or all-nine decoder.'})
data['updated'] = '2026-10-07'
path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
print(json.dumps({'nodes': len(data['nodes']), 'new_nodes': [n['id'] for n in new_nodes]}))
