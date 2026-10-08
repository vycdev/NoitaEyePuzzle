"""Summarize named results without a new Eye-data search."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
TRIAL = 'results/recency_legal_seed_design_v1/attempt_06/'
REVIEW = 'results/recency_legal_seed_trial_review_v1/'

def read(rel):
    return json.loads((ROOT / rel).read_bytes())

def digest(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()

source_review = read('results/recency_legal_seed_review_v1/attempt_16/REVIEW_RESULT.json')
assert source_review['status'] == 'PASS'
assert digest(TRIAL + 'SOURCE_FREEZE.json') == source_review['producer_source_freeze_sha256']
audit = read(REVIEW + 'REVIEW_RESULT_v3.json')
assert audit['status'] == 'INDEPENDENT_FINAL_AUDIT_COMPLETE'
assert digest(REVIEW + 'review_v3.py') == audit['source_sha256']
assert (ROOT / (REVIEW + 'SCOPE_CORRECTION.json')).is_file()
evaluation = read(TRIAL + 'EVALUATION_RESULT.json')
rows = []
for e, a in zip(evaluation['cases'], audit['cases']):
    cid = e['case_id']
    m = a['selected_metrics']
    assert cid == a['case_id'] and m['physical_recency_legal']
    assert (e['exact_key_entries'], e['exact_characters'], e['exact_body_count']) == (
        m['key_matches'], m['character_matches'], m['exact_bodies'])
    assert (m['key_count'], m['character_count'], m['body_count']) == (83, 914, 8)
    r = read(TRIAL + 'CASE_RESULT_' + cid + '.json')
    rows.append({
        'case_id': cid, 'search_status': r['status'],
        'repair_status': r['repair_status'], 'hard_search_status': r['hard_search_status'],
        'hard_chains_attempted': len(r['hard_search_records']),
        'exact_key_entries': m['key_matches'], 'key_entry_count': 83,
        'exact_characters': m['character_matches'], 'character_count': 914,
        'exact_bodies': m['exact_bodies'], 'body_count': 8,
        'exact_recovery': m['exact_key'] and m['exact_text'],
        'physically_legal': m['physical_recency_legal'],
        'unique_legal_candidates': r['unique_legal_candidate_count'],
        'illegal_seeds_repaired': r['initially_illegal_repaired_to_legal_count'],
        'repair_unique_scores': r['repair_unique_score_count'],
        'unique_joint_scores': r['unique_joint_maps_scored'],
    })
assert len(rows) == 4 and not any(r['exact_recovery'] for r in rows)
pins = [TRIAL + 'SOURCE_FREEZE.json', TRIAL + 'SELECTION_FREEZE.json',
        TRIAL + 'EVALUATION_RESULT.json', REVIEW + 'REVIEW_RESULT_v3.json',
        REVIEW + 'SCOPE_CORRECTION.json',
        'results/coordinate_largeblock_review_v1/DOMAIN_BOUND_V2_ADDENDUM_v2.json',
        'results/legal_seed_coordinate_checkpoint_v1/RUN_COUNT_COMPARISON.json',
        'results/legal_seed_coordinate_checkpoint_v1/PRIOR_ART_COMPARISON.json']
record = {
    'status': 'PROGRESS_GOAL_ACTIVE_UNSOLVED',
    'utc': datetime.now(timezone.utc).isoformat(),
    'page': 'research-map.html',
    'user_requests': ['Maintain a property-driven HTML decision tree with evidence, alternatives and revisit gates.',
                      'Distinguish new local results from established community novelty.'],
    'coordinate_calibration': {
        'two_ended_full_size': 'All30 fixed synthetic cases capped with no terminals.',
        'corrected_domain_bound_pilot': 'All4 endpoint cases capped. Sound tiny lower bounds, no demonstrated large-width capability gain.',
        'disposition': 'Deferred. No actual input run; larger budgets alone do not justify reopening.',
        'corrections': 'Unsound v1 domain rule and erroneous first independent-addendum interpretation preserved; corrected versions are authoritative.'},
    'merge_primitive': 'Coarsening never adds depth-one recency violations. Independent tiny checks cover13104 comparisons and945 repaired cases; no recovery follows merely from legality.',
    'legal_seed_trial': {
        'cases': rows, 'exact_recoveries': 0, 'case_count': 4,
        'all_eight_bodies_fitted': True, 'holdout': False,
        'review_scope': 'Independent chronological legality, channel scores, key/text metrics, selection seals and ranking conditional on saved contextual text scores. Native scoring had earlier controls; final audit did not independently rescore its text component.',
        'cap_limit': 'EN_925 exhausts available repair score allowance and skips all hard chains. The other three completed their heuristic chains; none establishes exhaustive search.',
        'disposition': 'Fresh exact-recovery gate failed. No actual Eye search is promoted. Any next method needs an explicit new rule and fresh controls, not a relabeling of these known answers.'},
    'forced_xxx_diagnostic': {
        'independent_replay': 'All aggregate counts agree:1198/384902 EN windows meet fiveXXX;0/270872 FI; exact scope is selected public first60percent prefixes, letters-only, overlapping914-character windows split at eight body boundaries.',
        'interpretation': 'Descriptive source diagnostic only; no language or mechanism exclusion.',
        'incident': 'Producer recursive search exposed trace fields in a truth-containing artifact before freeze. Independent exact-reference replay verifies counts but does not erase the exposure.'},
    'insertion_equivalence': 'Public cumulative-side-count proposal already represented in local equations;45 synthetic configurations and3105 ranks agree. No new actual-data constraint.',
    'novelty': 'No established community-first discovery. Public literature already covers broad homophonic, transposition and changing-state directions; exact local certificates have unestablished priority.',
    'process_corrections': [
        'Pretrial runner and evaluator bugs repaired and independently controlled in immutable attempt06 before generation.',
        'Root initial evaluator debugging tests preceded formal freeze; later independent post-freeze review is the approval basis.',
        'Final audit scope and stale source_path metadata corrected by separate addendum; original frozen records preserved.',
        'TRIAL_MENU retains its historical v5 pending-review status; SOURCE_FREEZE, independent attempt16 PASS and explicit root GO are authoritative for executed attempt06.'
    ],
    'new_actual_eye_search': False, 'no_solution_claim': True, 'gui_used': False,
    'pins': {p: digest(p) for p in pins}
}
with (OUT / 'RESULT.json').open('x', encoding='utf-8', newline='\n') as f:
    json.dump(record, f, ensure_ascii=False, indent=2)
    f.write('\n')
print(json.dumps({'status': record['status'], 'synthetic_exact': '0/4', 'new_actual_search': False}))
