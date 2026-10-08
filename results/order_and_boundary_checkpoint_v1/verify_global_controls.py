"""Independent synthetic controls for the frozen global-block native checker."""
import csv
import hashlib
import itertools
import json
import random
import subprocess
from datetime import datetime, timezone
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
ENGINE = ROOT / 'results/global_block_factor_gate_v1/cli_audit_revision_v2'
PERMS = list(itertools.permutations(range(3)))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def transformed(bodies, axes):
    return [digit for body, axis in zip(bodies, axes) for value in body
            for digit in [(value // (25, 5, 1)[slot]) % 5 for slot in PERMS[axis]]]


def decode(stream, width):
    output = []
    for start in range(0, len(stream) - 3 * width + 1, 3 * width):
        a, b, c = (stream[start + k * width:start + (k + 1) * width] for k in range(3))
        output.extend(25 * x + 5 * y + z for x, y, z in zip(a, b, c))
    return output


def native(bodies, widths, stem):
    inp = OUT / (stem + '.csv')
    with inp.open('x', encoding='ascii', newline='\n') as f:
        f.write(','.join(map(str, map(len, bodies))) + '\n')
        for body in bodies:
            f.write(','.join(map(str, body)) + '\n')
    with (OUT / (stem + '.log')).open('x', encoding='utf-8') as f:
        subprocess.run([str(ENGINE / 'global_block_factor_gate.exe'), str(inp),
            ','.join(map(str, widths)), '30', str(OUT / stem)], stdout=f, stderr=f, check=True)
    with (OUT / (stem + '.summary.tsv')).open(encoding='ascii') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def main():
    paths = [Path(__file__), ENGINE / 'global_block_factor_gate.cpp',
             ENGINE / 'global_block_factor_gate.exe', ENGINE / 'build_and_validate.py',
             ENGINE / 'RUN_SUMMARY.json']
    save('GLOBAL_CONTROL_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'pins': {p.relative_to(ROOT).as_posix(): sha(p) for p in paths},
        'menu': 'Six seeded two/three-body cases, every B=1..total+1, all joint axes. Five saved fullsize positives at planted B.',
        'seed': 2026100950, 'scope': 'Generated controls only; no actual input.'})
    assert sha(paths[1]) == 'd99205664811b47c49fdf3de4f15bb0172c50a395613b68b854437427a21b5d9'
    assert sha(paths[3]) == '5dae11d3c50ac82271d74236103bd927bf725ea1c2c100bdc95b11be48056369'
    receipt = json.loads(paths[4].read_bytes())
    assert sha(paths[2]) == receipt['checker_sha256']
    save('GLOBAL_CONTROL_EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'started_sha256': sha(OUT / 'GLOBAL_CONTROL_STARTED.json')})
    rng = random.Random(2026100950)
    checked = assignments = 0
    for index in range(6):
        bodies = [[rng.randrange(125) for _ in range(rng.randrange(1, 7))]
                  for _ in range(2 + index % 2)]
        total = sum(map(len, bodies))
        owners = [body for body, values in enumerate(bodies) for _ in range(3 * len(values))]
        rows = native(bodies, range(1, total + 2), 'oracle_' + str(index))
        for row in rows:
            width = int(row['B'])
            keys = [tuple(sorted({owners[start + k * width + j] for k in range(3)}))
                    for start in range(0, len(owners) - 3 * width + 1, 3 * width) for j in range(width)]
            minima = {key: 126 for key in keys}
            exact = 126
            for axes in itertools.product(range(6), repeat=len(bodies)):
                vector = decode(transformed(bodies, axes), width)
                exact = min(exact, len(set(vector)))
                supports = {key: set() for key in minima}
                for key, value in zip(keys, vector):
                    supports[key].add(value)
                for key, values in supports.items():
                    minima[key] = min(minima[key], len(values))
                assignments += 1
            bound = max(minima.values(), default=0)
            assert bound == int(row['bound']) and bound <= exact
            assert len(keys) == int(row['outputs'])
            checked += 1
    positives = []
    for width in (17, 101, 200, 457, 914):
        fixture = json.loads((ENGINE / f'positive_B{width}.json').read_bytes())
        vector = decode(transformed(fixture['body_values'], fixture['body_axes_perm_ids']), width)
        assert vector == fixture['plaintext_output_vector']
        row = native(fixture['body_values'], [width], 'positive_' + str(width))[0]
        assert int(row['bound']) <= len(set(vector)) <= fixture['alphabet_cap']
        positives.append({'B': width, 'bound': int(row['bound']), 'output_count': len(vector),
            'support': len(set(vector)), 'cap': fixture['alphabet_cap']})
    save('GLOBAL_CONTROL_VERIFICATION.json', {'status': 'PASS', 'width_cases': checked,
        'joint_axis_assignments': assignments, 'fullsize_positives': positives,
        'scope': 'Structural transform/bound correctness only; no language or Eye recovery.'})
    print(json.dumps({'status': 'PASS', 'width_cases': checked, 'joint_axis_assignments': assignments}))


if __name__ == '__main__':
    main()
