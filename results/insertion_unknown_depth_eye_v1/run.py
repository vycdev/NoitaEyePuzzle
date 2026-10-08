"""Frozen unknown-depth exploratory side search; no failure is an exclusion."""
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
    source = ROOT / 'results/insertion_unknown_depth_v1/attempt_08/search.cpp'
    exe = ROOT / 'results/insertion_unknown_depth_v1/attempt_08/search.exe'
    audit = ROOT / 'results/insertion_unknown_depth_review_v1/attempt_07/RESULT.json'
    assert json.loads(audit.read_bytes())['status'] == 'PASS'
    order_audit = ROOT / 'results/palette_factorization_checkpoint_v1/VERIFICATION.json'
    assert json.loads(order_audit.read_bytes())['full_unknown_palette_witnesses'] == 2
    pins = {str(p.relative_to(ROOT)): sha(p) for p in [Path(__file__), brief, solver, source, exe, audit, order_audit]}
    if sha(solver) != '7bff47c0645e1580ad8e5e3ffc671c08e45b44c99748a9a300631fdf75461d86':
        raise RuntimeError('solver pin mismatch')
    compiler_execution = json.loads((exe.parent / 'EXECUTION.json').read_bytes())
    assert sha(exe) == compiler_execution['binary_sha256']
    save('STARTED.json', {'utc': utc(), 'pins': pins, 'expected_input_sha256': expected,
        'hypothesis': '83-card fixed-depth insertion with unknown k in 0..82, common initial deck reset per complete body, one shared injective plaintext-to-rank map. Forward marker-omitted bodies with common first emitted label. Repeated-event rank relaxation only.',
        'menu': {'inventories': [20, 26, 30], 'search_seeds': [2026100960, 2026100961, 2026100962],
                 'direction': 'forward only', 'restarts': 8, 'proposals_per_restart': 100000, 'proposal': 'single bit flips and complementary swaps; k=sum(bits)' ,
                 'temperature': '6*(1/120)^(step/99999)', 'objective': 'uncovered distinct coefficient rows outside top-m rank bins +0.01*occupied bins'},
        'calibration': 'Independent saved-output review verifies all six unknown-depth plants: 3/6 exact repeated ranks, four full83coverage; one m26 control fits20 ranks but matches0/406 planted ranks. A side fit is not a complete key. Follow-up factorized order menus recovered two reused complete anonymous palette/deck controls from ciphertext and selected sides without supplied true palettes. Exploratory discovery only, no exclusion power.',
        'decision': 'Support<=m is a candidate side-bit relaxation only; it must still satisfy first-occurrence order, full encoder replay and content interpretation. No such witness found is UNKNOWN. No p-value, blind validation, or whole-family exclusion.',
        'novelty': 'Earlier Eye pass fixed k=41; this pass permits every insertion depth through single-bit moves. No unchanged rerun or larger cap.',
        'scope': 'First-eight snapshot reused; no raw/ninth/private fixture. Forward common-reset model only; no exclusions.',
        'candidate_followup': 'Only if support<=m, freeze a separate bounded first-occurrence completion using the selected sides; a full anonymous rank witness still needs plaintext interpretation.'})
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
    results = []
    for m, seed in zip([20, 26, 30], [2026100960, 2026100961, 2026100962]):
        input_file = OUT / f'coefficients_{m}.txt'
        with input_file.open('x', encoding='ascii', newline='\n') as f:
            f.write(f'83 {m} {len(rows)}\n')
            f.writelines(' '.join(map(str, row)) + '\n' for row in rows)
        output = OUT / f'inventory_{m}.json'
        if output.exists():
            raise RuntimeError('result exists')
        result = subprocess.run([str(exe), str(input_file), str(seed), str(output), str(m)], capture_output=True, text=True)
        if result.returncode:
            save(f'FAILURE_{m}.json', {'returncode': result.returncode, 'stdout': result.stdout, 'stderr': result.stderr})
            raise RuntimeError('search execution failed')
        selected = json.loads(output.read_bytes())
        bits = selected['side_bits']
        assert len(bits) == 82 and set(bits) <= {0, 1} and sum(bits) == selected['side_count']
        ranks = [(82 + sum(co * (2 * bit - 1) for co, bit in zip(row, bits))) // 2 for row in rows]
        assert len(set(ranks)) == selected['best_support']
        assert all(0 <= r < 83 for r in ranks)
        counts = sorted((ranks.count(r) for r in set(ranks)), reverse=True)
        missed = len(ranks) - sum(counts[:m])
        record = {'inventory': m, 'seed': seed, 'selected_depth': sum(bits), 'support': len(set(ranks)), 'uncovered_rows': missed,
                  'status': 'CANDIDATE_SIDE_RELAXATION' if missed == 0 else 'UNKNOWN_NO_WITNESS_FOUND',
                  'ranks_by_vertex': ranks, 'selected_source_sha256': sha(output)}
        results.append(record)
        print(json.dumps({k: v for k, v in record.items() if k != 'ranks_by_vertex'}), flush=True)
    save('RESULT.json', {'status': 'COMPLETE_EXPLORATORY_PASS', 'goal': 'ACTIVE_UNSOLVED',
        'actual_input_sha256': actual, 'coefficient_rows': len(rows),
        'repeated_event_count': sum(map(len, byrow.values())), 'cases': results,
        'limitations': 'Unknown insertion depth, forward, common reset and omitted markers. All-depth proposal support is not exhaustive search. Heuristic candidate search; no exclusions. First occurrences and full encoder/content remain unverified. No repeated unchanged search justified.'})


if __name__ == '__main__':
    main()
