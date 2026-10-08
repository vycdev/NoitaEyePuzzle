"""Verify the decision tree and preserve this bounded research checkpoint."""
from pathlib import Path
import hashlib
import json
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FOLDERS = [
    'results/branch_rules_checkpoint_v1',
    'results/contextual_lexical_design_v1',
    'results/contextual_lexical_review_v1',
    'results/contextual_lexical_trial_v1',
    'results/coordinate_singleton_eye_v1',
    'results/coordinate_singleton_review_v1',
    'results/coordinate_singleton_triples_v1',
    'results/coordinate_singleton_union_design_v1',
    'results/lexical_failure_mechanism_v1',
]
FILES = ['README.md', 'data/research-map.json', 'research-map.html',
         'web/research-map.css', 'web/research-map.js', 'web/research-map.template.html',
         'tests/test_research_map.cjs']


def read(path):
    return json.loads(path.read_bytes())


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write('\n')


def main():
    coordinate = read(OUT / 'COORDINATE_REVIEW_RESULT.json')
    union = read(OUT / 'UNION_REVIEW_RESULT.json')
    lexical = read(ROOT / 'results/contextual_lexical_review_v1/REVIEW_RESULT.json')
    assert coordinate['status'] == union['status'] == 'PASS'
    assert lexical['status'] == 'PASS_WITH_METADATA_ERRATUM'
    save('RESULT.json', {
        'status': 'PROGRESS_GOAL_ACTIVE_UNSOLVED',
        'user_request': 'Maintain an offline HTML decision tree of cryptographic methods, required properties, evidence, progress and explicit stopping/revisit rules.',
        'page': 'research-map.html',
        'page_changes': 'Group immediate child choices as properties/gates, methods and tests while retaining true parents. Add per-selected-branch descendant status counts and existing ledger shortlists. Preserve rule paths, seven routes, stopped-test review, entry conditions, evidence and revisit gates.',
        'coordinate': {
            'new_screen_widths': [115, 203], 'new_excluded_widths_at_cap30': [115, 129],
            'inconclusive_widths': [130, 203], 'excluded_bound_range': [31, 47],
            'verified_factors': coordinate['factors_verified'],
            'verified_axis_counts': coordinate['axis_counts_verified'],
            'scope': coordinate['limitations'],
            'combined_with_prior_result': 'B1..129 excluded at cap30 only under the same forward phase-zero, unknown whole-body-order, six-axis, omitted-marker injective-codebook framing. Widths above203 have no singleton-owned output by body-length geometry; no exclusion there.'},
        'union_gate': {
            'status': 'CALIBRATION_ONLY',
            'new_root_controls': union['synthetic_cases'],
            'literal_order_axis_assignments': union['literal_order_axis_assignments'],
            'scope': 'Nonzero exact tiny minima: accepted at minimum, rejected one below minimum, literal witnesses match and forced caps stay UNKNOWN. Producer full-size positives retained; all five iid nulls excluded atB136 but all remain partial atB150. No actual-input union run.'},
        'lexical': {
            'status': 'POST_ANSWER_DIAGNOSTIC_ONLY',
            'finding': 'Known FI_065 true key ranks above prior selected key in aggregate under contextual scoring, but body5 and isolated unseen-word counterexample remain adverse. This does not change the failed3/4 fresh recovery gate.',
            'review': 'Every old token probability reconstructed exactly; normalized character distributions checked. Renewal normalizer valid. Metadata removed-mass .25 corrected to .5 in an erratum; actual scoring mixture correct.',
            'next': 'A scientifically justified revised objective or fresh control evaluation must be frozen separately; no actual Eye language search follows this diagnostic in this checkpoint.'},
        'preservation': 'Earlier overwritten coordinate control harnesses reconstructed to their exact pinned hashes; failed designs/attempts and normalization/metadata errata preserved.',
        'no_solution_claim': True, 'raw_ninth_read': False, 'gui_used': False,
        'next_research_options': [
            'Freeze a cap30 singleton-union actual menu only after calibration and preserve partial-witness scope.',
            'Develop and freeze language-scoring improvements using training data, then run separate complete-recovery controls.',
            'Compare the other open routes using their stated entry and revisit conditions rather than repeating capped schedules.']})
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
    pins = {rel: hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() for rel in FILES}
    save('PAGE_VERIFICATION.json', {'status': 'PASS', 'checks': checks, 'sha256': pins,
                                   'visual_inspection': False, 'gui_used': False})
    source = (ROOT / 'results/breadth_lexical_order_checkpoint_v1/preserve.py').read_text(encoding='utf-8')
    source = '\n'.join('FOLDERS = ' + repr(FOLDERS) if line.startswith('FOLDERS = ') else
                       'FILES = ' + repr(FILES) if line.startswith('FILES = ') else line
                       for line in source.splitlines()) + '\n'
    with (OUT / 'preserve.py').open('x', encoding='utf-8', newline='\n') as f:
        f.write(source)
    print(json.dumps({'status': 'PASS', 'page_checks': len(checks), 'archive_ready': True}))


if __name__ == '__main__':
    main()
