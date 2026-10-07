"""Independent literal witness review from saved benchmarks; no Eye input."""
import hashlib
import json
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
BENCH = ROOT / 'results/anchored_natural_benchmark_v1'
MENU = [('window', 'EN'), ('window', 'FI'), ('whole', 'EN'), ('whole', 'FI')]

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return json.loads(p.read_text(encoding='utf-8-sig'))
def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2); f.write('\n')

def main():
    selected = [BENCH / 'STARTED.json', ROOT / 'results/anchored_placement_v1/STARTED.json',
        ROOT / 'results/anchored_placement_v1/COMPLETION.json',
        ROOT / 'results/anchored_placement_peer_v1/attempt_06/STARTED.json',
        ROOT / 'results/anchored_placement_peer_v1/attempt_06/COMPLETION.json',
        ROOT / 'results/fullbody_checkpoint_v1/REVIEW_RESULT.json']
    for stage, lang in MENU:
        case = BENCH / f'{stage}_{lang}_new'
        selected += [case / n for n in ['EXECUTION.json', 'PROCESS_STATUS.json', 'RESULT.json']]
    save('NATURAL_REVIEW_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'source_sha256': sha(Path(__file__)),
        'pins': {p.relative_to(ROOT).as_posix(): sha(p) for p in selected},
        'menu': 'All four fixed anchored benchmark cases; independent literal reconstruction of successful keys, messages and spans using only pinned public fixtures/books. Verify generated and peer receipts, then compare existing baseline node counts. No Eye/raw/ninth/private reads.'})
    save('NATURAL_REVIEW_EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat()})
    manifest = read(BENCH / 'STARTED.json')
    for path, expected in manifest['pins'].items(): assert sha(ROOT / path) == expected, path
    controls_start = read(ROOT / 'results/anchored_placement_v1/STARTED.json')
    for path, expected in controls_start['sources'].items(): assert sha(ROOT / path) == expected, path
    controls = read(ROOT / 'results/anchored_placement_v1/COMPLETION.json')
    assert controls['status'] == 'PASS' and controls['half_oracle_comparisons'] == 8192
    assert len(controls['tiny_solver_cases']) == 120 and controls['fixed_four_label_cases'] == 2 and controls['cap_preserved']
    peer_dir = ROOT / 'results/anchored_placement_peer_v1/attempt_06'
    peer_start = read(peer_dir / 'STARTED.json'); peer = read(peer_dir / 'COMPLETION.json')
    for key in ['gate', 'oracle']:
        assert sha(ROOT / peer_start[key + '_path']) == peer_start[key + '_sha256'].lower()
    assert peer['status'] == 'PASS' and peer['case_count'] == 17 and peer['public_predicate_matches_scalar_all_cases']
    source = {}
    for lang, entry in manifest['corpora'].items():
        p = ROOT / entry['path']; assert sha(p) == entry['sha256']
        lines = p.read_text(encoding='utf-8').splitlines()
        first = [i for i, s in enumerate(lines) if s.startswith('*** START OF THE PROJECT GUTENBERG EBOOK ') and s.rstrip().endswith('***')]
        last = [i for i, s in enumerate(lines) if s.startswith('*** END OF THE PROJECT GUTENBERG EBOOK ') and s.rstrip().endswith('***')]
        assert len(first) == len(last) == 1 and first[0] < last[0]
        text = unicodedata.normalize('NFC', unicodedata.normalize('NFC', '\n'.join(lines[first[0]+1:last[0]])).upper())
        source[lang] = ''.join(c for c in text if c in entry['alphabet'])
        assert len(source[lang]) == entry['length']
    rows = []; literal_messages = 0
    for stage, lang in MENU:
        case = BENCH / f'{stage}_{lang}_new'; r = read(case / 'RESULT.json'); ps = read(case / 'PROCESS_STATUS.json')
        assert ps['status'] == 'PROCESS_COMPLETE' and ps['returncode'] == 0
        assert (r['stage'], r['language'], r['variant']) == (stage, lang, 'new')
        if r['status'] == 'MATCHED_FINITE_SOURCE':
            entry = manifest['corpora'][lang]
            data = read(ROOT / f'scratch/variable_unit_natural_calibration_v2/{lang}_result.json')
            plant = data['plant']; key = {int(k): v for k, v in r['solver']['key'].items()}
            used = set(c for body in plant['bodies'] for c in body)
            assert set(key) == used and all(1 <= len(v) <= 3 for v in key.values())
            assert all(key[c] == data['dictionary'][c] for c in used)
            text = source[lang][entry['start']:entry['start']+8000] if stage == 'window' else source[lang]
            decoded = [''.join(key[c] for c in body) for body in plant['bodies']]
            assert decoded == plant['plaintexts'] == r['decoded']
            base = entry['start'] if stage == 'whole' else 0
            expected = [[a+base, b+base] for a, b in zip(plant['starts'], plant['ends'])]
            assert r['spans'] == expected
            for plain, (a, b) in zip(decoded, r['spans']):
                assert text[a:b] == plain; literal_messages += 1
            assert all(r['checks'].values())
        else:
            assert (stage, lang, r['status']) == ('whole', 'EN', 'UNKNOWN_NODE_CAP')
            assert r['solver']['nodes'] == 200000 and r['solver']['key'] is None and r['decoded'] is None
        rows.append({'case': case.name, 'status': r['status'], 'nodes': r['solver']['nodes'],
            'seconds': r['elapsed_seconds'], 'used_labels': len(r['used_labels']),
            'anchor_metrics': r['solver'].get('anchor_metrics')})
    assert literal_messages == 24
    old = read(ROOT / 'results/fullbody_checkpoint_v1/REVIEW_RESULT.json')['natural_benchmark']['cases']
    base_fi = next(x for x in old if x['case'] == 'whole_FI_base')
    assert base_fi['nodes'] == 163491 and rows[3]['nodes'] == 161377
    save('NATURAL_REVIEW_RESULT.json', {'status': 'PASS_SCOPED_REVIEW', 'goal': 'ACTIVE_UNSOLVED',
        'half_oracle_comparisons': 8192, 'tiny_solver_cases': 120, 'fixed_solver_cases': 2,
        'independent_predicate_cases': 17, 'benchmark': rows, 'literal_messages_checked': literal_messages,
        'finnish_baseline_nodes': base_fi['nodes'], 'finnish_node_reduction': 2114,
        'finnish_reduction_percent': 100*2114/base_fi['nodes'],
        'full_english_still_unknown': True, 'material_recovery_gain_demonstrated': False,
        'limits': ['Reused public plants, not blind validation.', 'Unused dictionary entries not recovered.',
            'Single timings do not establish a stable speedup.', 'No new variable-unit Eye search justified.'],
        'eye_solution': False})
    print(json.dumps({'status': 'PASS_SCOPED_REVIEW', 'literal_messages': literal_messages, 'finnish_node_reduction': 2114}))

if __name__ == '__main__':
    if sys.flags.optimize: raise ValueError('Optimized Python disables required assertions')
    main()
