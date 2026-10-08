"""Build the research tree and preserve the reviewed, bounded checkpoint."""
from pathlib import Path
import hashlib
import json
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FOLDERS = [
    'results/breadth_next_test_v1',
    'results/contextual_eye_review_v1',
    'results/contextual_eye_search_v1',
    'results/contextual_fresh_recovery_v1',
    'results/contextual_fresh_review_v1',
    'results/coordinate_prefix_eye_v1',
    'results/coordinate_prefix_review_v1',
    'results/coordinate_prefix_support_v1',
    'results/coordinate_singleton_union_eye_v1',
    'results/generated_word_model_v1',
    'results/union_context_checkpoint_v1',
]
FILES = ['README.md', 'data/research-map.json', 'research-map.html',
         'web/research-map.css', 'web/research-map.js', 'web/research-map.template.html',
         'tests/test_research_map.cjs', 'scripts/build_research_map.py']


def read(rel):
    return json.loads((ROOT / rel).read_bytes())


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(obj, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def main():
    union = read('results/union_context_checkpoint_v1/UNION_EYE_REVIEW_RESULT.json')
    prefix = read('results/union_context_checkpoint_v1/PREFIX_REVIEW_RESULT.json')
    fresh = read('results/contextual_fresh_review_v1/REVIEW_RESULT_v13.json')
    eye = read('results/contextual_eye_review_v1/REVIEW_RESULT_v2.json')
    correction = read('results/contextual_eye_review_v1/SCOPE_CORRECTION.json')
    assert union['status'] == prefix['status'] == fresh['status'] == eye['status'] == 'PASS'
    assert correction['status'] == 'SCOPE_CORRECTION_TO_REVIEW_NOTE'
    assert set(union['excluded_widths_at_cap30']) | set(prefix['excluded_widths_at_cap30']) == set(range(130, 301))
    assert correction['source_result_sha256'] == hashlib.sha256(
        (ROOT / correction['source_result']).read_bytes()).hexdigest()
    save('RESULT.json', {
        'status': 'PROGRESS_GOAL_ACTIVE_UNSOLVED',
        'user_request': 'Maintain an offline HTML decision tree of cryptographic methods, properties, evidence, progress and explicit stopping/revisit conditions.',
        'page': 'research-map.html',
        'page_changes': 'Add independently reviewed coordinate and language-search results, fresh synthetic controls, model-design scope, and a bounded breadth note. Preserve seven routes, direct-child navigation, inherited rules, filters, pins, evidence links and explicit revisit gates.',
        'coordinate': {
            'union_new_excluded_widths': union['excluded_widths_at_cap30'],
            'union_factors_verified': union['factors_verified'],
            'union_axis_masks_verified': union['axis_masks_verified'],
            'prefix_new_excluded_widths': prefix['excluded_widths_at_cap30'],
            'prefix_assignments_covered_per_width': prefix['assignment_space_per_width'],
            'prefix_certificate': prefix['certificate'],
            'combined_with_preceding_checkpoints': 'B=1..300 excluded only for the stated first-eight unknown-order coordinate model at cap30.',
            'scope': prefix['scope'],
            'partial_witness_limit': 'The other 16 singleton-union paths replay to full global output support121..125; none is a cap30 full-coordinate witness.',
            'remaining': 'B301 onward, all-nine unknown ordering, other phases, directions, markers, transforms and noninjective mappings remain open.'},
        'contextual_language': {
            'fresh_control_result': 'Four of four generated EN/FI controls exactly recovered; baseline1/4 and soft-legal2/4. All eight bodies fitted, no held-out result, one source per language.',
            'fresh_review': 'Independent review v13 verifies candidate sets, legal seed filters, rankings, per-map recency pools, objective scores, selected maps and truth metrics.',
            'fresh_review_freeze_limit': 'STARTED_v13 externally pins the final source. Its inherited audit helper still checks the old STARTED record; root GO verified the v13 source hash and all trial pins separately.',
            'actual_result': 'Completed EN/FI pipelines produced24 unique maps each, zero legal inputs and zero finalists. UNKNOWN_NO_FINALIST, no language or method exclusion.',
            'actual_independent_review': 'All48 candidates violate full chronological recency. None satisfies all five A-B-A same-class equalities; all use fewer than24 plaintext classes.',
            'scope_correction': 'The five A-B-A pairs force equal plaintext classes. The separate24-class packing bound is an upper bound. The correction supersedes contrary wording in the frozen initial audit note.',
            'next': 'Design and calibrate a distinct method producing legal seeds with coordinated class changes and the known equality components before another actual-input search.'},
        'generated_word_model': 'Training-only order-one Witten-Bell word generator, fixed one-half mixture, passed synthetic normalization/segmentation checks. No candidate, truth or target scoring and no independent recovery result.',
        'breadth': 'Bounded review found no justified new test among the reviewed alternatives; no family closed.',
        'execution_notes': ['Initial native compilation failed at the default temporary-directory rename. Retrying the same source with TMP and TEMP in the workspace succeeded; independent scalar controls passed before actual prefix review.', 'Failed review drafts, unused original Eye driver, superseding versions and scope corrections are preserved rather than rewritten.'],
        'no_solution_claim': True,
        'raw_ninth_read': False,
        'gui_used': False,
        'input_scope': 'This finishing script reads only named review results, ledger/page sources and explicit checkpoint folders for preservation; it does not reopen the input representation or protected private fixture.'
    })
    checks = []
    for command in [['python', 'scripts/build_research_map.py'],
                    ['python', 'scripts/build_research_map.py', '--check'],
                    ['node', 'tests/test_research_map.cjs']]:
        result = subprocess.run(command, cwd=ROOT, capture_output=True)
        checks.append({'command': command, 'exit_code': result.returncode,
                       'stdout': result.stdout.decode('utf-8', errors='replace'),
                       'stderr': result.stderr.decode('utf-8', errors='replace')})
        if result.returncode:
            save('PAGE_CHECK_FAILURE.json', {'status': 'FAIL', 'checks': checks})
            raise SystemExit(result.returncode)
    ledger = read('data/research-map.json')
    pins = {rel: hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() for rel in FILES}
    save('PAGE_VERIFICATION.json', {'status': 'PASS', 'checks': checks, 'sha256': pins,
        'nodes': len(ledger['nodes']), 'routes': sum(n['kind'] == 'route' for n in ledger['nodes']),
        'scoped_exclusions': sum(n['status'] == 'excluded' for n in ledger['nodes']),
        'visual_inspection': False, 'gui_used': False})
    source = (ROOT / 'results/branch_rules_checkpoint_v1/preserve.py').read_text(encoding='utf-8')
    source = '\n'.join('FOLDERS = ' + repr(FOLDERS) if line.startswith('FOLDERS = ') else
                       'FILES = ' + repr(FILES) if line.startswith('FILES = ') else line
                       for line in source.splitlines()) + '\n'
    with (OUT / 'preserve.py').open('x', encoding='utf-8', newline='\n') as stream:
        stream.write(source)
    print(json.dumps({'status': 'PASS', 'page_checks': len(checks), 'nodes': len(ledger['nodes']), 'archive_ready': True}))


if __name__ == '__main__':
    main()
