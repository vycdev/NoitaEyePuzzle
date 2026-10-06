"""Exact translated-support lower bound for a shared, reset 83-cycle rotor."""
import argparse
from datetime import datetime, timezone
import hashlib
import itertools
import json
from pathlib import Path
import random
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/clocked_rotor_union_root_v1'
CAP_SECONDS = 55
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(folder, name, value):
    with (folder / name).open('x', encoding='utf-8', newline='\n') as out:
        json.dump(value, out, indent=2)
        out.write('\n')


def union_bound(sets, modulus):
    """Normalize coordinate zero for first label; enumerate distinct others."""
    started = time.monotonic()
    mask = (1 << modulus) - 1
    shifts = []
    for values in sets:
        bits = sum(1 << value for value in values)
        shifts.append([((bits << s) | (bits >> (modulus-s))) & mask
                       for s in range(modulus)])
    count, best, witness = 0, modulus + 1, None
    for tail in itertools.permutations(range(1, modulus), len(sets)-1):
        if count % 1024 == 0 and time.monotonic()-started > CAP_SECONDS:
            return {'status': 'UNKNOWN_TIME_CAP', 'settings': count}
        coords = (0, *tail)
        bits = 0
        for row, coordinate in zip(shifts, coords):
            bits |= row[coordinate]
        value = bits.bit_count()
        if value < best:
            best, witness = value, coords
        count += 1
    return {'status': 'COMPLETE', 'lower_bound': best,
            'witness_coordinates': witness, 'settings': count}


def literal_full_coordinate_oracle(sets, modulus):
    best = modulus + 1
    # Full bijections independently include every absolute first coordinate.
    for coordinates in itertools.permutations(range(modulus)):
        support = set()
        for values, coordinate in zip(sets, coordinates):
            for value in values:
                support.add((value + coordinate) % modulus)
        best = min(best, len(support))
    return best


def residues(bodies, modulus):
    result = [set() for _ in range(modulus)]
    for body in bodies:
        for position, label in enumerate(body):
            result[label].add(-position % modulus)
    return result


def controls():
    n3 = 0
    subsets = [set(i for i in range(3) if mask & (1 << i)) for mask in range(8)]
    for sets in itertools.product(subsets, repeat=3):
        result = union_bound(sets, 3)
        assert result['status'] == 'COMPLETE'
        assert result['lower_bound'] == literal_full_coordinate_oracle(sets, 3)
        n3 += 1
    rng = random.Random(2026100601)
    n5 = 0
    for width in (3, 4):
        for _ in range(128):
            sets = [{i for i in range(5) if rng.randrange(2)} for _ in range(width)]
            result = union_bound(sets, 5)
            assert result['lower_bound'] == literal_full_coordinate_oracle(sets, 5)
            n5 += 1
    x = list(range(83))
    rng.shuffle(x)
    inverse = [x.index(i) for i in range(83)]
    q = rng.sample(range(83), 27)
    bodies = [[inverse[(i + rng.choice(q)) % 83] for i in range(length)]
              for length in LENGTHS]
    r = residues(bodies, 83)
    chosen = sorted(range(83), key=lambda a: (-len(r[a]), a))[:4]
    results = []
    for width in (3, 4):
        answer = union_bound([r[a] for a in chosen[:width]], 83)
        assert answer['status'] == 'COMPLETE' and answer['lower_bound'] <= len(q)
        true_support = {(value+x[a]) % 83 for a in chosen[:width] for value in r[a]}
        assert true_support <= set(q)
        results.append({'width': width, **answer})
    return {'status': 'PASS', 'all_n3_residual_triples': n3,
            'seeded_n5_triples_and_quadruples': n5,
            'oracle': 'all full coordinate bijections, literal modular set union',
            'positive_83': {'events': sum(LENGTHS), 'codebook_size': 27,
                            'observed_labels': sum(bool(s) for s in r),
                            'selected_labels': chosen, 'bounds': results},
            'seed': 2026100601}


def main():
    assert sys.flags.optimize == 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls', 'actual'])
    args = parser.parse_args()
    folder = OUT / args.mode
    folder.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).resolve()
    source_hash = sha(source.read_bytes())
    protocol = {'utc': datetime.now(timezone.utc).isoformat(), 'mode': args.mode,
                'source': str(source.relative_to(ROOT)), 'source_sha256': source_hash,
                'model': 'c_i=x^-1(i+q(p_i) mod83); x bijective, shared injective q; phase0 reset per body',
                'menu': 'Top four labels by descending number of distinct negative occurrence phases, label ascending on ties; exact distinct-coordinate unions for first3 and first4',
                'budget': '55 seconds per bound; a cap is UNKNOWN and supplies no exclusion',
                'decision': 'A COMPLETE lower bound greater than K excludes this exact model with codebook size at most K. It constructs no full key.',
                'scope': 'First8 reused bodies only; markers omitted; no ninth; fixed common step nonzero modulo83 equivalent after coordinate rescaling; arbitrary per-body offsets outside model'}
    if args.mode == 'actual':
        brief = (ROOT/'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
        matches = re.findall(r'^SHA256:\s*([a-f0-9]{64})$', brief, re.M)
        assert len(matches) == 1
        expected = matches[0]
        control_path = OUT/'controls/result.json'
        control_bytes = control_path.read_bytes()
        control = json.loads(control_bytes)
        assert control['status'] == 'PASS' and control['source_sha256'] == source_hash
        protocol.update(input_path='scratch/luna_first_eight_input_v1.json', expected_sha256=expected,
                        controls_sha256=sha(control_bytes))
    save(folder, 'STARTED.json', protocol)
    save(folder, 'EXECUTION_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
                                         'source_sha256': source_hash})
    if args.mode == 'controls':
        result = controls()
    else:
        raw = (ROOT/protocol['input_path']).read_bytes()
        assert sha(raw) == expected
        rows = json.loads(raw)['body_rows']
        assert [row[0] for row in rows] == NAMES
        bodies = [row[1] for row in rows]
        assert list(map(len, bodies)) == LENGTHS
        assert set(itertools.chain.from_iterable(bodies)) == set(range(83))
        r = residues(bodies, 83)
        chosen = sorted(range(83), key=lambda a: (-len(r[a]), a))[:4]
        bounds = [{'width': width, **union_bound([r[a] for a in chosen[:width]], 83)}
                  for width in (3, 4)]
        result = {'status': 'COMPLETE' if all(b['status']=='COMPLETE' for b in bounds) else 'UNKNOWN',
                  'input_sha256': expected, 'events': sum(map(len,bodies)),
                  'selected_labels': chosen,
                  'selected_residual_sets': [sorted(r[a]) for a in chosen],
                  'label_residual_cardinalities': list(map(len,r)), 'bounds': bounds,
                  'strongest_complete_lower_bound': max((b['lower_bound'] for b in bounds if b['status']=='COMPLETE'), default=None),
                  'scope': protocol['scope'], 'plaintext_or_key': False}
    result['source_sha256'] = source_hash
    save(folder, 'result.json', result)
    save(folder, 'COMPLETION.json', {'utc': datetime.now(timezone.utc).isoformat(),
         'status': result['status'], 'source_sha256': source_hash,
         'result_sha256': sha((folder/'result.json').read_bytes())})
    print(json.dumps(result))


if __name__ == '__main__':
    main()
