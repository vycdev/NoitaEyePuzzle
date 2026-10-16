#!/usr/bin/env python3
"""53 source-only gate: can the fixed greeting identify exact27 active actions?"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_greeting_affine_20261016'
LIB = 'scripts/tier1_letter_affine_logs.py'
LIB_PIN = '134e74e76230e0e9f9de02fcbd85a59f5c94c3e5bf47bd757b8d263dbfa4e4cd'
SOURCE = 'results/archive_greeting_source_20261016/'
PINS = {
    LIB: LIB_PIN,
    SOURCE + 'SOURCE_RECEIPT.json': 'ce85d6eec043ce6b712fff88b34809a1b1bbfc7ff11f05e6f8e7c4a9db815b57',
    SOURCE + 'generated/CRIB_HYPOTHESES.json': 'ee97c322e2f73bc7476a0fb61a82e19c798f9b63e16f7454a149f9fedfa49e92',
}
END = datetime(2026, 10, 16, 10, 15, tzinfo=timezone.utc)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=True, indent=2) + '\n', encoding='ascii', newline='\n')


def coefficients(text, letters):
    where = {ch: i for i, ch in enumerate(letters)}
    u = len(letters)
    counts = [0] * u
    counts[where[text[0]]] = 1
    rows = []
    for ch in text[1:]:
        row = counts[:] + [0] * u
        row[u + where[ch]] = 1
        rows.append(row)
        counts[where[ch]] += 1
    return rows


def main(out):
    assert datetime.now(timezone.utc) < END, 'Original local window expired.'
    assert out.is_relative_to(ROOT / 'results') and not out.exists(), 'Fresh owned results output required.'
    raw_inputs, inputs = {}, []
    for path, expected in PINS.items():
        raw = (ROOT / path).read_bytes()
        assert sha(raw) == expected, path
        raw_inputs[path] = raw
        inputs.append({'path': path, 'bytes': len(raw), 'SHA256': expected})
    spec = importlib.util.spec_from_file_location('immutable27_source_gate53', ROOT / LIB)
    lib = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(lib)
    assert len(lib.LOG) == 82 and set(lib.LOG) == set(range(1, 83))
    # Exact arithmetic sanity checks, with nontrivial modular rank differences.
    assert len(lib.Space([([2], 0)], 1, 2).rows) == 0
    assert len(lib.Space([([2], 0)], 1, 41).rows) == 1
    assert len(lib.Space([([1, 1], 0), ([1, -1], 0)], 2, 2).rows) == 1
    assert len(lib.Space([([1, 1], 0), ([1, -1], 0)], 2, 41).rows) == 2
    packet = json.loads(raw_inputs[SOURCE + 'generated/CRIB_HYPOTHESES.json'])
    # Source packet schema is pinned; no generated or rewritten source spelling.
    records = packet['hypotheses']
    assert {r['id'] for r in records} == {'GREETING_L', 'GREETING_S'}
    results = []
    out.mkdir(parents=True)
    for record in sorted(records, key=lambda r: r['id']):
        text = record['text'][:98]
        assert len(text) == (91 if record['id'] == 'GREETING_L' else 98)
        letters = ''.join(sorted(set(text)))
        rows = coefficients(text, letters)
        n = 2 * len(letters)
        spaces = [lib.Space([(row, 0) for row in rows], n, p) for p in (2, 41)]
        ranks = [len(s.rows) for s in spaces]
        assert all(s.consistent for s in spaces)
        assert all(len(s.nullspace) == n - len(s.rows) for s in spaces)
        eligible = all(rank == n for rank in ranks)
        memberships = [aid for aid, alphabet in lib.ALPHABETS.items() if set(text) <= set(alphabet)]
        assert len(memberships) == 4
        row = {'source_format': record['id'], 'characters': len(text), 'source_UTF8_SHA256': sha(text.encode('utf-8')),
               'active_letters_Unicode_order': letters, 'active_letter_count': len(letters),
               'variables': n, 'equation_rows': len(rows), 'field_primes': [2, 41], 'ranks': ranks,
               'nullities': [n - rank for rank in ranks], 'full_active_identifiability_PASS': eligible,
               'membership_aliases': memberships,
               'unused_actions_stay_unknown': {aid: len(alphabet) - len(letters) for aid, alphabet in lib.ALPHABETS.items()}}
        results.append(row)
    result = {'status': 'SOURCE_GATE_PASS' if any(r['full_active_identifiability_PASS'] for r in results) else 'UNCLEAR_PREPARATION_STOPPED',
              'time': datetime.now(timezone.utc).isoformat(), 'source_formats': results,
              'physical_coefficient_systems': 2, 'logical_membership_cases': 8,
              'eligible_source_formats': [r['source_format'] for r in results if r['full_active_identifiability_PASS']],
              'canonical_payload_accesses': 0, 'actual_cipher_trials': 0, 'free_action_entries_filled': 0,
              'is_SIGNAL': False, 'fitted_recovery_gate_credit': 0,
              'gate': 'Rank2u in BOTH F2/F41 for active source letters; no rank-deficient actual trial or gate relaxation.',
              'limits': 'Only the already fixed L91/S98 source formats and exact27 independent affine letter actions. '
                        'Source identifiability alone does not establish the crib or a full decoder; inactive actions remain unknown.'}
    save(out / 'RANK_GATE.json', result)
    save(out / 'INPUTS_RANK.json', inputs)
    source = Path(__file__).read_bytes()
    save(out / 'RANK_MANIFEST.json', {'source': {'path': Path(__file__).relative_to(ROOT).as_posix(), 'bytes': len(source), 'SHA256': sha(source)},
         'artifacts': [{'path': p.name, 'bytes': p.stat().st_size, 'SHA256': sha(p.read_bytes())} for p in sorted(out.iterdir()) if p.is_file()],
         'dependencies': 'Python3.12 standard library; pinned27 exact finite-field Space',
         'regeneration': 'python scripts/greeting_affine_rank_gate.py --out FRESH_OWNED_RESULTS_PATH',
         'clock': 'Original local deadline2026-10-16 10:15UTC retained; global deadline unchanged.'})
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=OUT)
    main(parser.parse_args().out.resolve())
