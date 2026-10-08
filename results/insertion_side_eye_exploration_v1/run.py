"""One frozen forward-only exploratory side search; heuristic failures are UNKNOWN."""
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def utc():
    return datetime.now(timezone.utc).isoformat()


def main():
    if sys.flags.optimize:
        raise RuntimeError('assertions disabled')
    brief = ROOT / 'scratch/luna_breadth_brief_v3.md'
    expected = next(re.fullmatch(r'SHA256: ([0-9a-f]{64})', line).group(1)
                    for line in brief.read_text(encoding='utf-8-sig').splitlines()
                    if re.fullmatch(r'SHA256: ([0-9a-f]{64})', line))
    solver = ROOT / 'results/fixed_insertion_exact_v2/solver.py'
    source = ROOT / 'results/insertion_support_search_v3/search.cpp'
    exe = ROOT / 'results/insertion_support_search_v3/search.exe'
    pins = {str(p.relative_to(ROOT)): sha(p) for p in [Path(__file__), brief, solver, source, exe]}
    if sha(solver) != '7bff47c0645e1580ad8e5e3ffc671c08e45b44c99748a9a300631fdf75461d86':
        raise RuntimeError('solver pin mismatch')
    compiler_execution = json.loads((exe.parent / 'EXECUTION.json').read_bytes())
    assert sha(exe) == compiler_execution['executable_sha256']
    save('STARTED.json', {'utc': utc(), 'pins': pins, 'expected_input_sha256': expected,
        'hypothesis': '83-card fixed-depth insertion at k=41, common initial deck reset per complete body, one shared injective plaintext-to-rank map. Forward marker-omitted bodies with common first emitted label. Repeated-event rank relaxation only.',
        'menu': {'inventories': [20, 26, 30], 'search_seeds': [2026100860, 2026100861, 2026100862],
                 'direction': 'forward only', 'restarts': 8, 'swaps_per_restart': 100000,
                 'temperature': '6*(1/120)^(step/99999)', 'objective': 'uncovered distinct coefficient rows outside top-m rank bins +0.01*occupied bins'},
        'calibration': 'Fresh initial menu recovered every repeated-event rank in 4/6 plants, but none covered83labels. New endpoint-key menu recovered4/6; exactly2/6 covered83labels and both had exact ranks/sides. These small controls justify an exploratory candidate search only, not a complete solver or an exclusion test.',
        'decision': 'Support<=m is a candidate side-bit relaxation only; it must still satisfy first-occurrence order, full encoder replay and content interpretation. No such witness found is UNKNOWN. No p-value, blind validation, or whole-family exclusion.',
        'scope': 'First-eight snapshot reused; no raw/ninth/private fixture. Reverse is unsupported because distinct first labels cannot share the same post-first side-vector frame.'})
    save('EXECUTION.json', {'utc': utc(), 'pins': pins})
    path = ROOT / 'scratch/luna_first_eight_input_v1.json'
    raw = path.read_bytes()
    actual = hashlib.sha256(raw).hexdigest()
    assert actual == expected
    bodies = json.loads(raw)['body_rows']
    assert [len(v) for _, v in bodies] == [98, 102, 117, 101, 136, 123, 118, 119]
    assert set(c for _, seq in bodies for c in seq) == set(range(83))
    assert len({seq[0] for _, seq in bodies}) == 1
    spec = importlib.util.spec_from_file_location('frozen_exprs', solver)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    byrow = {}
    for name, seq in bodies:
        labels, forms = mod.exprs(seq, 83)
        for t, form in enumerate(forms):
            if form is None:
                continue
            a, coeff = form
            assert 2 * a + sum(coeff.values()) == 82
            row = tuple(coeff.get(label, 0) for label in labels)
            byrow.setdefault(row, []).append([name, t, seq[t]])
    rows = sorted(byrow)
    save('REPRESENTATION.json', {'actual_input_sha256': actual, 'body_rows': bodies,
         'side_tag_labels': labels, 'vertices': [{'coefficients': row, 'events': byrow[row]} for row in rows],
         'scope': 'Saved authorized first-eight representation for independent result replay; no ninth.'})
    input_file = OUT / 'coefficients.txt'
    with input_file.open('x', encoding='ascii') as f:
        f.write(f'83 41 {len(rows)}\n')
        f.writelines(' '.join(map(str, row)) + '\n' for row in rows)
    results = []
    for m, seed in zip([20, 26, 30], [2026100860, 2026100861, 2026100862]):
        output = OUT / f'inventory_{m}.json'
        if output.exists():
            raise RuntimeError('result exists')
        result = subprocess.run([str(exe), str(input_file), str(seed), str(output), str(m)], capture_output=True, text=True)
        if result.returncode:
            save(f'FAILURE_{m}.json', {'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
            raise RuntimeError('search execution failed')
        selected = json.loads(output.read_bytes())
        bits = selected['side_bits']
        assert len(bits) == 82 and set(bits) <= {0, 1} and sum(bits) == 41
        ranks = [(82 + sum(co * (2 * bit - 1) for co, bit in zip(row, bits))) // 2 for row in rows]
        assert len(set(ranks)) == selected['best_support']
        assert all(0 <= r < 83 for r in ranks)
        counts = sorted((ranks.count(r) for r in set(ranks)), reverse=True)
        missed = len(ranks) - sum(counts[:m])
        record = {'inventory': m, 'seed': seed, 'support': len(set(ranks)), 'uncovered_rows': missed,
                  'status': 'CANDIDATE_SIDE_RELAXATION' if missed == 0 else 'UNKNOWN_NO_WITNESS_FOUND',
                  'ranks_by_vertex': ranks, 'selected_source_sha256': sha(output)}
        results.append(record)
        print(json.dumps({k: v for k, v in record.items() if k != 'ranks_by_vertex'}), flush=True)
    save('RESULT.json', {'status': 'COMPLETE_EXPLORATORY_PASS', 'goal': 'ACTIVE_UNSOLVED',
        'actual_input_sha256': actual, 'coefficient_rows': len(rows),
        'repeated_event_count': sum(map(len, byrow.values())), 'cases': results,
        'limitations': 'One fixed insertion depth, forward, common reset and omitted markers. Heuristic candidate search; no exclusions. First occurrences and full encoder/content remain unverified. No repeated unchanged search justified.'})


if __name__ == '__main__':
    main()
