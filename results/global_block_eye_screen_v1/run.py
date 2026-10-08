"""Frozen global-block support screen; markers omitted, known prefix only."""
import bisect
import csv
import hashlib
import itertools
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
INPUT = 'scratch/luna_first_eight_input_v1.json'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
PERMS = list(itertools.permutations(range(3)))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def now():
    return datetime.now(timezone.utc).isoformat()


def freeze(relative):
    engine = (ROOT / relative).resolve()
    assert engine.is_relative_to(ROOT / 'results')
    lines = BRIEF.read_text(encoding='utf-8-sig').splitlines()
    hashes = [line[len('SHA256: '):].strip() for line in lines if line.startswith('SHA256: ')]
    assert len(hashes) == 1 and len(hashes[0]) == 64
    paths = [Path(__file__), engine / 'global_block_factor_gate.cpp',
             engine / 'global_block_factor_gate.exe', engine / 'build_and_validate.py',
             engine / 'RUN_SUMMARY.json',
             ROOT / 'results/order_and_boundary_checkpoint_v1/verify_global_controls.py',
             ROOT / 'results/order_and_boundary_checkpoint_v1/GLOBAL_CONTROL_VERIFICATION.json']
    assert all(p.is_file() for p in paths)
    controls = json.loads(paths[-1].read_bytes())
    assert controls['status'] == 'PASS' and controls['joint_axis_assignments'] == 7020
    assert [row['B'] for row in controls['fullsize_positives']] == [17, 101, 200, 457, 914]
    save('STARTED.json', {'utc': now(),
        'pins': {p.relative_to(ROOT).as_posix(): sha(p) for p in paths},
        'engine': engine.relative_to(ROOT).as_posix(),
        'input_path': INPUT, 'input_sha256_from_brief': hashes[0],
        'model': 'Concatenate the eight bodies in their frozen order, each with one independent fixed input digit-slot permutation. Decode complete global coordinate blocks across body boundaries.',
        'menu': {'names': NAMES, 'lengths': LENGTHS, 'body_axis_choices': [list(p) for p in PERMS],
            'B': 'every integer 1..914 inclusive', 'initial_phase': 0, 'direction': 'forward',
            'shared_output_codebook_cap': 30, 'process_time_cap_seconds': 300},
        'bound': 'Group decoded triples by the set of 1..3 body-axis variables used; for each group enumerate every axis combination. Maximum group minimum support is a necessary lower bound only.',
        'trailing_policy': 'Ignore the final incomplete GLOBAL block. This is a prefix test and does not assume the ninth body is absent or truncate blocks at body boundaries.',
        'decision': 'A verified group minimum >30 excludes that B only in this declared model. A bound <=30 is UNKNOWN, not a compatible complete axis/key witness. Errors/time caps are UNKNOWN.',
        'limits': 'First eight extensively reused; markers omitted; fixed body order/phase/direction. B>914 has no complete block in this prefix and is unconstrained. No claim about arbitrary ordering, other phases, directions, larger/noninjective codebooks, or language.'})
    print('Frozen before input read')


def execute():
    protocol = json.loads((OUT / 'STARTED.json').read_bytes())
    for relative, expected in protocol['pins'].items():
        assert sha(ROOT / relative) == expected, relative
    save('EXECUTION.json', {'utc': now(), 'protocol_sha256': sha(OUT / 'STARTED.json')})
    raw = (ROOT / INPUT).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == protocol['input_sha256_from_brief']
    rows = json.loads(raw)['body_rows']
    assert [r[0] for r in rows] == NAMES
    assert [len(r[1]) for r in rows] == LENGTHS
    assert all(type(c) is int and 0 <= c < 83 for _, row in rows for c in row)
    assert len({c for _, row in rows for c in row}) == 83
    with (OUT / 'input.csv').open('x', encoding='ascii', newline='\n') as f:
        f.write(','.join(map(str, LENGTHS)) + '\n')
        for _, row in rows:
            f.write(','.join(map(str, row)) + '\n')
    executable = ROOT / protocol['engine'] / 'global_block_factor_gate.exe'
    try:
        with (OUT / 'native.log').open('x', encoding='utf-8') as log:
            completed = subprocess.run([str(executable), str(OUT / 'input.csv'),
                ','.join(map(str, range(1, 915))), '30', str(OUT / 'screen')],
                stdout=log, stderr=log, timeout=300)
        assert completed.returncode == 0, completed.returncode
        with (OUT / 'screen.summary.tsv').open(encoding='ascii') as f:
            summary = list(csv.DictReader(f, delimiter='\t'))
        assert [int(row['B']) for row in summary] == list(range(1, 915))
        for row in summary:
            b = int(row['B'])
            assert int(row['outputs']) == (914 // b) * b
            assert (row['decision'] == 'EXCLUDED') == (int(row['bound']) > 30)
        unknown = [int(row['B']) for row in summary if int(row['bound']) <= 30]
        save('RESULT.json', {'status': 'COMPLETE_FINITE_BOUND_SCREEN_PENDING_INDEPENDENT_CERTIFICATES',
            'settings': 914, 'excluded_width_count': 914 - len(unknown),
            'unknown_widths': unknown, 'minimum_reported_group_bound': min(int(r['bound']) for r in summary),
            'input_sha256': sha(OUT / 'input.csv'),
            'summary_sha256': sha(OUT / 'screen.summary.tsv'),
            'witness_sha256': sha(OUT / 'screen.witness.tsv'),
            'scope': protocol['limits'], 'key_or_plaintext': False})
        print(json.dumps({'settings': 914, 'excluded_width_count': 914 - len(unknown), 'unknown_widths': unknown}))
    except Exception as error:
        save('FAILURE.json', {'status': 'UNKNOWN', 'exception': type(error).__name__, 'detail': str(error)})
        raise


def verify():
    # Replay only the newly saved numeric representation. The actual input is
    # not opened a second time. Certificates independently enumerate all axes
    # of one recorded group per width, enough to certify each claimed bound.
    protocol = json.loads((OUT / 'STARTED.json').read_bytes())
    result = json.loads((OUT / 'RESULT.json').read_bytes())
    assert sha(OUT / 'input.csv') == result['input_sha256']
    assert sha(OUT / 'screen.summary.tsv') == result['summary_sha256']
    assert sha(OUT / 'screen.witness.tsv') == result['witness_sha256']
    lines = (OUT / 'input.csv').read_text(encoding='ascii').splitlines()
    bodies = [list(map(int, line.split(','))) for line in lines[1:]]
    assert list(map(len, bodies)) == LENGTHS
    chunks = []
    starts = [0]
    for body in bodies:
        triples = [(v // 25, v // 5 % 5, v % 5) for v in body]
        chunks.append([[t[s] for t in triples for s in p] for p in PERMS])
        starts.append(starts[-1] + 3 * len(body))
    owners = [(bisect.bisect_right(starts, q) - 1, q - starts[bisect.bisect_right(starts, q) - 1])
              for q in range(starts[-1])]
    with (OUT / 'screen.summary.tsv').open(encoding='ascii') as f:
        summary = list(csv.DictReader(f, delimiter='\t'))
    certificates = []
    permutations_checked = 0
    for row in summary:
        b = int(row['B'])
        group = tuple(map(int, row['bound_group_body_sets'].split(';')[0].split(',')))
        positions = []
        for start in range(0, (914 // b) * 3 * b, 3 * b):
            for j in range(b):
                coordinates = [owners[start + j + axis * b] for axis in range(3)]
                if tuple(sorted({body for body, _ in coordinates})) == group:
                    positions.append(coordinates)
        assert positions
        local = {body: j for j, body in enumerate(group)}
        best = 126
        hist = {}
        for axes in itertools.product(range(6), repeat=len(group)):
            decoded = {sum(chunks[body][axes[local[body]]][offset] * (25, 5, 1)[axis]
                           for axis, (body, offset) in enumerate(coords)) for coords in positions}
            count = len(decoded)
            hist[count] = hist.get(count, 0) + 1
            best = min(best, count)
            permutations_checked += 1
        assert best == int(row['bound']), (b, best, row['bound'])
        certificates.append({'B': b, 'group_body_indices': list(group),
            'triple_count': len(positions), 'support_histogram': hist,
            'verified_lower_bound': best, 'excluded_at_cap30': best > 30})
    unknown = [c['B'] for c in certificates if not c['excluded_at_cap30']]
    assert unknown == result['unknown_widths']
    save('CERTIFICATES.json', {'status': 'PASS', 'certificates': certificates})
    save('VERIFICATION.json', {'status': 'PASS', 'verified_widths': len(certificates),
        'group_axis_assignments_checked': permutations_checked,
        'excluded_width_count': len(certificates) - len(unknown), 'unknown_widths': unknown,
        'certificate_sha256': sha(OUT / 'CERTIFICATES.json'),
        'criterion': 'Every group-axis assignment independently enumerated for one certificate group per width. No joint-axis feasibility inferred.',
        'scope': protocol['limits'], 'key_or_plaintext': False})
    print(json.dumps({'status': 'PASS', 'widths': len(certificates), 'unknown_widths': unknown}))


if __name__ == '__main__':
    assert sys.flags.optimize == 0
    if sys.argv[1] == 'freeze':
        freeze(sys.argv[2])
    elif sys.argv[1] == 'execute':
        execute()
    elif sys.argv[1] == 'verify':
        verify()
    else:
        raise ValueError('Expected freeze, execute, or verify')
