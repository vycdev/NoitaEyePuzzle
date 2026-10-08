"""Frozen all-body-order coordinate screen with independent factor replay."""
from datetime import datetime, timezone
import hashlib
import importlib.util
from itertools import permutations
import json
from pathlib import Path
import sys

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
INPUT = 'scratch/luna_first_eight_input_v1.json'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'
ENGINE = ROOT / 'results/coordinate_order_gate_v1/global_order_gate.py'
REVIEW = ROOT / 'results/coordinate_order_review_v1'
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def now():
    return datetime.now(timezone.utc).isoformat()


def freeze():
    # Read the declared hash from the literal brief line before actual input access.
    lines = BRIEF.read_text(encoding='utf-8-sig').splitlines()
    hashes = [line[len('SHA256: '):].strip() for line in lines if line.startswith('SHA256: ')]
    assert len(hashes) == 1 and len(hashes[0]) == 64
    review = REVIEW.read_text(encoding='utf-8-sig')
    assert '**PASS for using `order_min_bound` as a numeric necessary singleton-group bound**' in review
    paths = [Path(__file__), ENGINE, REVIEW,
             ROOT / 'results/coordinate_order_gate_v1/STARTED.json',
             ROOT / 'results/coordinate_order_gate_v1/CONTROL_RESULTS.json']
    save('STARTED.json', {'utc': now(), 'pins': {p.relative_to(ROOT).as_posix(): sha(p) for p in paths},
        'input_path': INPUT, 'input_sha256_from_brief': hashes[0],
        'menu': {'widths': 'all integers1..136', 'order': 'all40320 permutations of eight complete bodies',
                 'body_names': NAMES, 'body_lengths': LENGTHS, 'axes': list(permutations(range(3))),
                 'direction': 'forward', 'phase': 0, 'injective_codebook_cap': 30},
        'model': 'Concatenate whole marker-omitted bodies in any order with one of six fixed digit-slot axes per body. Decode complete global blocks, ignoring only the final incomplete block.',
        'bound': 'For each body and prefix residue, minimize support over six axes of all wholly-contained global blocks. Exact bottleneck subset DP minimizes their maximum over all body orders. Cross-body blocks are ignored by this necessary relaxation, not reset or truncated in the model.',
        'decision': 'Verified bound>30 excludes that width for every body order in this framing; <=30 meansUNKNOWN, never a compatible full witness. Widths>136 have no wholly-contained blocks and this bound is identically0.',
        'data_scope': 'Firsteight reused. No private or ninth raw input. Public nine-derived research has been read previously; no statistically untouched holdout is claimed.',
        'limitations': 'Does not cover other directions/phases/markers, noninjective plaintext mappings, or widths>136. No language or plaintext inference.'})
    print('FROZEN_BEFORE_ACTUAL_INPUT')


def execute():
    protocol = json.loads((OUT / 'STARTED.json').read_bytes())
    for rel, expected in protocol['pins'].items():
        assert sha(ROOT / rel) == expected, rel
    save('EXECUTION.json', {'utc': now(), 'protocol_sha256': sha(OUT / 'STARTED.json')})
    raw = (ROOT / INPUT).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == protocol['input_sha256_from_brief']
    rows = json.loads(raw)['body_rows']
    assert [r[0] for r in rows] == NAMES
    bodies = [r[1] for r in rows]
    assert list(map(len, bodies)) == LENGTHS
    assert all(type(c) is int and 0 <= c < 83 for b in bodies for c in b)
    assert len({c for b in bodies for c in b}) == 83
    save('REPRESENTATION.json', {'body_rows': rows, 'input_sha256': protocol['input_sha256_from_brief']})
    spec = importlib.util.spec_from_file_location('order_bound', ENGINE)
    engine = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(engine)
    results = []
    for width in range(1, 137):
        item = engine.screen(bodies, width)
        results.append({'B': width, 'bound': item['order_min_bound'],
            'order': item['minimizing_order_zero_based'],
            'factors': [[f['min_support'] for f in b] for b in item['factor_cache']],
            'status': 'EXCLUDED_CAP30' if item['order_min_bound'] > 30 else 'UNKNOWN'})
    save('FACTORS.json', results)
    excluded = [r['B'] for r in results if r['bound'] > 30]
    unknown = [r['B'] for r in results if r['bound'] <= 30]
    save('RESULT.json', {'status': 'COMPLETE_PENDING_INDEPENDENT_REPLAY', 'width_count': len(results),
        'excluded_widths_at_cap30': excluded, 'unknown_widths_at_cap30': unknown,
        'bounds': [[r['B'], r['bound']] for r in results],
        'representation_sha256': sha(OUT / 'REPRESENTATION.json'), 'factors_sha256': sha(OUT / 'FACTORS.json'),
        'goal': 'ACTIVE_UNSOLVED', 'key_or_plaintext': False, 'scope': protocol['limitations']})
    print(json.dumps({'status': 'COMPLETE', 'excluded_count': len(excluded), 'unknown_widths': unknown}))


def verify():
    # Independent residue-first, axis-first direct flatten/slice implementation.
    # Only the saved authorized representation is replayed, no raw input reread.
    result = json.loads((OUT / 'RESULT.json').read_bytes())
    assert sha(OUT / 'REPRESENTATION.json') == result['representation_sha256']
    assert sha(OUT / 'FACTORS.json') == result['factors_sha256']
    bodies = [r[1] for r in json.loads((OUT / 'REPRESENTATION.json').read_bytes())['body_rows']]
    records = json.loads((OUT / 'FACTORS.json').read_bytes())
    streams = [[[d[p] for c in body for d in [(c//25, c//5%5, c%5)] for p in axis]
                for axis in permutations(range(3))] for body in bodies]
    factor_count = axis_count = 0
    for row in records:
        width, lower = row['B'], row['bound']
        for bi, body in enumerate(bodies):
            for residue in range(width):
                counts = []
                for stream in streams[bi]:
                    outputs = set()
                    for token in range((-residue) % width, len(body) - width + 1, width):
                        chunk = stream[3*token:3*(token+width)]
                        outputs.update(25*a + 5*b + c for a,b,c in zip(chunk[:width], chunk[width:2*width], chunk[2*width:]))
                    counts.append(len(outputs))
                assert min(counts) == row['factors'][bi][residue], (width, bi, residue)
                factor_count += 1
                axis_count += 6
        # Threshold reachability proves no order has all factors strictly below
        # the claimed minimum; this is separate from the producer's min-max DP.
        reachable = {0}
        for mask in range(256):
            if mask not in reachable:
                continue
            prefix = sum(LENGTHS[i] for i in range(8) if mask & (1 << i))
            for bi in range(8):
                if not mask & (1 << bi) and row['factors'][bi][prefix % width] < lower:
                    reachable.add(mask | (1 << bi))
        assert 255 not in reachable
        assert sorted(row['order']) == list(range(8))
        prefix, attained = 0, 0
        for bi in row['order']:
            attained = max(attained, row['factors'][bi][prefix % width])
            prefix += LENGTHS[bi]
        assert attained == lower
    assert [r['B'] for r in records] == list(range(1, 137))
    save('VERIFICATION.json', {'status': 'PASS', 'widths': len(records), 'factors_independently_recomputed': factor_count,
        'body_axis_residue_counts': axis_count, 'order_optima': 'All136 proved by independent strict-threshold reachability and attained witnesses',
        'excluded_widths_at_cap30': result['excluded_widths_at_cap30'],
        'unknown_widths_at_cap30': result['unknown_widths_at_cap30'],
        'scope': 'Necessary singleton-block support bound only; order witness need not minimize full global support and need not be lexicographically first.',
        'raw_input_reread': False, 'key_or_plaintext': False})
    print(json.dumps({'status': 'PASS', 'factor_count': factor_count, 'axis_count': axis_count,
                      'excluded_count': len(result['excluded_widths_at_cap30'])}))


if __name__ == '__main__':
    {'freeze': freeze, 'execute': execute, 'verify': verify}[sys.argv[1]]()
