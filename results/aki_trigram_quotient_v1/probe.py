"""Finite algebra of the specified 25-cell machine; no Eye or language input."""
import hashlib
import importlib.util
import json
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT / 'scripts/aki_25cell_source_screen.py'
EXPECTED = 'cb791c618fc17bc35a1134bfdfac26b8cbe84d2b2529dbebb33d8ddf614fe7c5'


def write(name, value):
    with (HERE / name).open('x', encoding='utf-8', newline='\n') as out:
        json.dump(value, out, indent=2)
        out.write('\n')


def main():
    write('STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(), 'source': str(SOURCE.relative_to(ROOT)),
        'source_sha256': EXPECTED, 'runner_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'menu': {'domains': [list(range(83)), list(range(125))], 'taps_one_based': [3, 19],
                 'count': 'Exact full permutations and tapped origin positions after three sequential commands.'},
        'actual_input_or_public_corpus_access': False,
    })
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == EXPECTED
    spec = importlib.util.spec_from_file_location('aki', SOURCE)
    aki = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(aki)
    identity = tuple(range(25))
    triples = {}
    direct_checks = 0
    for n in range(125):
        digits = (n // 25, (n // 5) % 5, n % 5)
        perm = identity
        direct = identity
        for op in digits:
            perm = aki.apply_by_permutation(perm, op)
            direct = aki.apply_literal_lua(direct, op)
        assert perm == direct and sorted(perm) == list(range(25))
        triples[n] = perm
        direct_checks += 1
    results = {}
    for size in (83, 125):
        classes = defaultdict(list)
        for n in range(size):
            classes[triples[n]].append(n)
        taps = {}
        for tap in (2, 18):
            outputs = defaultdict(list)
            for n in range(size):
                outputs[triples[n][tap]].append(n)
            taps[str(tap + 1)] = {
                'reachable_cells_one_based': [n + 1 for n in sorted(outputs)],
                'reachable_count': len(outputs),
                'unreachable_cells_one_based': [n + 1 for n in range(25) if n not in outputs],
                'multiplicities': {str(n + 1): len(values) for n, values in sorted(outputs.items())},
                'triples_by_origin_cell_one_based': {str(n + 1): values for n, values in sorted(outputs.items())},
            }
        results[str(size)] = {
            'unique_full_permutations': len(classes),
            'class_size_histogram': dict(sorted(Counter(map(len, classes.values())).items())),
            'classes': [values for values in classes.values()], 'taps': taps,
        }
    outside = [n for n in range(83, 125) if triples[n] not in {triples[v] for v in range(83)}]
    result = {'status': 'COMPLETE_FINITE_ALGEBRA', 'direct_assignment_checks': direct_checks,
              'domains': results, 'outside83_with_new_permutation': outside,
              'actual_input_or_public_corpus_access': False,
              'scope': 'Exact simplified 25-cell rules only. Input domains are declared menus, not a fresh empirical Eye observation. An injective reset translates reached origin cells into reachable plaintext symbols in any current state.'}
    write('result.json', result)
    write('COMPLETION.json', {
        'status': result['status'], 'result_sha256': hashlib.sha256((HERE / 'result.json').read_bytes()).hexdigest(),
        'unique_permutations': {k: v['unique_full_permutations'] for k, v in results.items()},
        'tap_reachable_counts': {k: {t: r['reachable_count'] for t, r in v['taps'].items()} for k, v in results.items()},
        'new_outside83': len(outside),
    })
    print((HERE / 'COMPLETION.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    main()
