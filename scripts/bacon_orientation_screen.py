"""Finite fixed-table Bacon screen with an explicit pre-input protocol.

Each body may choose its own direction and phase. This is deliberately a
necessary compatibility screen, not language fitting or an attribution.
"""
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
ALPHABET = 'ABCDEFGHIKLMNOPQRSTVWXYZ'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def frame(digits, mapping, reverse, phase):
    ordered = list(reversed(digits)) if reverse else digits
    count = max(0, (len(ordered) - phase) // 5)
    codes = []
    first_invalid = None
    for group in range(count):
        offset = phase + 5 * group
        bits = [mapping[d] for d in ordered[offset:offset + 5]]
        code = sum(bit << (4 - j) for j, bit in enumerate(bits))
        codes.append(code)
        if code >= 24 and first_invalid is None:
            first_invalid = {'group': group, 'oriented_digit_offset': offset,
                             'digits': ordered[offset:offset + 5], 'bits': bits, 'code': code}
    passed = bool(count) and first_invalid is None
    return {'reverse': reverse, 'phase': phase, 'complete_groups': count,
            'ignored_prefix_digits': min(phase, len(ordered)),
            'ignored_suffix_digits': max(0, len(ordered) - phase - 5 * count),
            'passes': passed, 'first_invalid': first_invalid,
            'decoded': ''.join(ALPHABET[c] for c in codes) if passed else None}


def main(out):
    protocol = json.loads((out / 'STARTED.json').read_text(encoding='utf-8'))
    if sha(Path(__file__)) != protocol['source_sha256']:
        raise RuntimeError('source changed after protocol')
    dependency = ROOT / protocol['dependency']['path']
    if sha(dependency) != protocol['dependency']['sha256']:
        raise RuntimeError('parser dependency changed')
    for gate in protocol['gates']:
        path = ROOT / gate['path']
        if sha(path) != gate['sha256']:
            raise RuntimeError('control gate changed')
        if json.loads(path.read_text(encoding='utf-8-sig'))['status'] != 'PASS':
            raise RuntimeError('control gate failed')
    spec = importlib.util.spec_from_file_location('frozen_bacon_controls', dependency)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    source = ROOT / protocol['input']['path']
    if source != ROOT / 'scratch/luna_first_eight_input_v1.json':
        raise RuntimeError('only isolated first-eight input allowed')
    raw = source.read_bytes()
    if hashlib.sha256(raw).hexdigest() != protocol['input']['sha256']:
        raise RuntimeError('input mismatch')
    rows = json.loads(raw)['body_rows']
    if len(rows) != 8 or len({name for name, _ in rows}) != 8:
        raise RuntimeError('expected eight distinct bodies')
    if sum(len(seq) for _, seq in rows) != 914:
        raise RuntimeError('expected 914 labels')
    if any(type(c) != int or c not in range(83) for _, seq in rows for c in seq):
        raise RuntimeError('invalid canonical label')
    results = []
    checks = 0
    for mapping in itertools.product((0, 1), repeat=5):
        if len(set(mapping)) != 2:
            continue
        bodies = []
        for name, labels in rows:
            digits = [d for c in labels for d in (c // 25, (c // 5) % 5, c % 5)]
            frames = []
            for reverse in (False, True):
                for phase in range(5):
                    record = frame(digits, mapping, reverse, phase)
                    if record['passes'] != module.framing_fast(digits, mapping, reverse, phase):
                        raise RuntimeError('literal witness and reviewed parser disagree')
                    frames.append(record)
                    checks += 1
            bodies.append({'name': name, 'digits': len(digits), 'framings': frames,
                           'has_passing_framing': any(f['passes'] for f in frames)})
        common_frames = set.intersection(*[
            {(f['reverse'], f['phase']) for f in b['framings'] if f['passes']}
            for b in bodies])
        results.append({'mapping': list(mapping), 'bodies': bodies,
                        'common_global_framings': [list(f) for f in sorted(common_frames)],
                        'survives_all_eight': all(b['has_passing_framing'] for b in bodies)})
    survivors = [r['mapping'] for r in results if r['survives_all_eight']]
    if checks != 2400 or len(results) != 30:
        raise RuntimeError('incomplete menu')
    completion = {'status': 'COMPLETE', 'input_sha256': protocol['input']['sha256'],
                  'maps_tested': 30, 'body_framings_tested': checks,
                  'surviving_maps': survivors, 'surviving_map_count': len(survivors),
                  'common_global_settings_tested': 300,
                  'common_global_settings_surviving': sum(len(r['common_global_framings']) for r in results),
                  'scope': 'Canonical three-digit expansion of the isolated first eight bodies; one fixed nonconstant orientation-to-bit map; fixed Bacon codes0..23; independent body directions/phases; partial framing ends ignored. Initial markers and ninth omitted.',
                  'limits': 'A survivor is syntactic compatibility only. No arbitrary reordered Bacon table, moving classifier, physical layout traversal beyond canonical order/reverse, other carrier, language fit or historical attribution is tested.'}
    for name, data in [('records.json', results), ('COMPLETION.json', completion)]:
        with (out / name).open('x', encoding='utf-8', newline='\n') as file:
            file.write(json.dumps(data, indent=2) + '\n')
    print(json.dumps(completion))


if __name__ == '__main__':
    if sys.flags.optimize:
        raise RuntimeError('optimized Python is forbidden')
    if len(sys.argv) != 2:
        raise SystemExit('usage: python scripts/bacon_orientation_screen.py NEW_OUTPUT_DIRECTORY')
    main(Path(sys.argv[1]))
