"""Finite exploratory unknown-side search on previously generated controls."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
SOURCE = ROOT / 'results/fixed_insertion_rank_graph_v3/controls.json'
CLANG = Path('C:/Program Files/LLVM/bin/clang++.exe')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def main():
    if sys.flags.optimize:
        raise RuntimeError('assertions must be enabled')
    pins = {p.name: sha(p) for p in [Path(__file__), OUT / 'search.cpp', SOURCE]}
    save('STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins,
        'menu': {'case_indices': [0, 2, 4, 6, 7, 8], 'N': 83, 'k': 41, 'rng_seeds': list(range(2026100800, 2026100806)),
                 'restarts': 8, 'swaps_per_restart': 100000, 'temperature': '6 * (1/120)^(step/99999)', 'inventories': [20,26,30,20,26,30],
                 'objective': 'minimize events outside the most frequent m ranks plus 0.01 times distinct ranks; no plaintext or planted side bits supplied to executable'},
        'scope': 'Exploratory method on reused generated controls. Not blinded, not actual data. First-occurrence order and full decoding are outside this relaxation. Failure is UNKNOWN, never exclusion.'})
    compiler_temp = OUT / 'compiler_tmp'
    compiler_temp.mkdir()
    compile_environment = dict(os.environ, TEMP=str(compiler_temp), TMP=str(compiler_temp))
    compiled = subprocess.run([str(CLANG), '-std=c++17', '-O2', str(OUT / 'search.cpp'), '-o', str(OUT / 'search.exe')], capture_output=True, text=True, env=compile_environment)
    save('COMPILE.json', {'returncode': compiled.returncode, 'stdout': compiled.stdout, 'stderr': compiled.stderr})
    if compiled.returncode:
        raise RuntimeError('compilation failed; preserve this attempt')
    save('EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins, 'executable_sha256': sha(OUT / 'search.exe')})
    cases = json.loads(SOURCE.read_bytes())
    results = []
    for run, index in enumerate([0, 2, 4, 6, 7, 8]):
        case = cases[index]
        rows = []
        for v in case['vertices']:
            row = [0] * 82
            for j, coefficient in v['coefficients_nonzero']:
                row[j] = coefficient
            rows.append(row)
        input_file = OUT / f'case_{index}.txt'
        with input_file.open('x', encoding='ascii') as f:
            f.write(f'83 41 {len(rows)}\n')
            f.writelines(' '.join(map(str, row)) + '\n' for row in rows)
        output_file = OUT / f'case_{index}_search.json'
        if output_file.exists():
            raise RuntimeError('result exists')
        result = subprocess.run([str(OUT / 'search.exe'), str(input_file), str(2026100800 + run), str(output_file), str([20,26,30,20,26,30][run])], capture_output=True, text=True)
        if result.returncode:
            save(f'case_{index}_FAILURE.json', {'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
            raise RuntimeError('search failed')
        selected = json.loads(output_file.read_bytes())
        bits = selected['side_bits']
        assert len(bits) == 82 and sum(bits) == 41 and set(bits) <= {0, 1}
        ranks = []
        for row in rows:
            dot = sum(c * (2 * b - 1) for c, b in zip(row, bits))
            assert dot % 2 == 0 and -82 <= dot <= 82
            ranks.append((82 + dot) // 2)
        assert len(set(ranks)) == selected['best_support']
        record = {'case_index': index, 'kind': case['kind'], 'seed': case['seed'],
                  'best_support': len(set(ranks)), 'declared_inventory': [20,26,30,20,26,30][run], 'events_outside_top_inventory': len(ranks)-sum(sorted([ranks.count(r) for r in set(ranks)],reverse=True)[:[20,26,30,20,26,30][run]]), 'input_sha256': sha(input_file), 'search_output_sha256': sha(output_file),
                  'scope': 'Feasible side-bit relaxation only; no complete deck or plaintext witness'}
        if case['kind'] == 'positive':
            # Evaluate only after the executable has saved its selection.
            deck = case['initial_deck'][:]
            first = deck.pop(case['rank_key']['A'])
            deck.insert(41, first)
            labels = [i for i in range(83) if i != first]
            truth = [int(deck.index(label) < 41) for label in labels]
            correct = sum(a == b for a, b in zip(bits, truth))
            record.update({'planted_inventory': case['alphabet_size'], 'side_bits_correct_up_to_mirror': max(correct, 82 - correct),
                           'exact_side_recovery_up_to_mirror': correct in (0, 82)})
        results.append(record)
        print(json.dumps(record), flush=True)
    save('RESULT.json', {'status': 'COMPLETED_SYNTHETIC_EXPLORATION', 'cases': results,
                         'decision': 'Use complete exact side recovery and prospective calibration to judge usefulness. No actual-data search authorized by these reused exploratory controls.'})


if __name__ == '__main__':
    main()
