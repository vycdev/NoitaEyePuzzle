"""Necessary transcript property of universally repeat-free periodic encoders.

Neighboring phase images must be disjoint when every plaintext pair is legal.
Repeated labels at gaps +/-1 modulo the period are therefore forbidden.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'results/coordinate_order_eye_v1/REPRESENTATION.json'
INPUT_SHA = '45128c58c7477f781d61b632fe66d7f71876fa3b5321947d2fb0ae03694b9dd3'
PROTOCOL = ROOT / 'results/periodic_norepeat_v1/PROTOCOL.json'
NAMES = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4']
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
PERIOD = 83


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def witnesses(cipher, period):
    by_label = {}
    for i, label in enumerate(cipher):
        by_label.setdefault(label, []).append(i)
    found = []
    for label, indices in by_label.items():
        for i, j in itertools.combinations(indices, 2):
            if (j-i) % period in {1, period-1}:
                found.append({'i': i, 'j': j, 'label': label,
                              'gap': j-i, 'gap_mod_period': (j-i) % period})
    return sorted(found, key=lambda r: (r['i'], r['j']))


def controls():
    rng = random.Random(2026100807)
    total = positives = sampled_events = 0
    by_period = {}
    for period in [3, 4]:
        passed = failed = 0
        for flat in itertools.product(range(3), repeat=2*period):
            maps = [flat[2*t:2*t+2] for t in range(period)]
            images_disjoint = all(set(maps[t]).isdisjoint(maps[(t+1) % period]) for t in range(period))
            literal_no_repeat = all(maps[t][a] != maps[(t+1) % period][b]
                                    for t in range(period) for a in range(2) for b in range(2))
            assert images_disjoint == literal_no_repeat
            if images_disjoint:
                passed += 1
                # Exercise every initial phase, including the last-to-first wrap.
                for offset in range(period):
                    cipher = [maps[(i+offset) % period][rng.randrange(2)] for i in range(3*period+2)]
                    assert not witnesses(cipher, period)
                    sampled_events += len(cipher)
            else:
                failed += 1
            total += 1
        by_period[str(period)] = {'universally_no_repeat': passed, 'has_legal_repeat': failed}
        positives += passed
    assert witnesses([0, 1, 2, 3, 0], 5) == [
        {'i': 0, 'j': 4, 'label': 0, 'gap': 4, 'gap_mod_period': 4}]
    assert any(w['i'] == 0 and w['j'] == 6 for w in witnesses([0, 1, 2, 3, 4, 1, 0], 5))
    plant_events = 0
    for case in range(12):
        k = rng.randint(1, 40)
        step = rng.randint(k, PERIOD-k)
        wheel = list(range(PERIOD))
        rng.shuffle(wheel)
        for offset in [0, 1, 82, rng.randrange(PERIOD)]:
            cipher = [wheel[(rng.randrange(k)+step*i+offset) % PERIOD] for i in range(250)]
            assert all(a != b for a, b in zip(cipher, cipher[1:]))
            assert not witnesses(cipher, PERIOD)
            plant_events += len(cipher)
    return {'phase_map_assignments': total, 'by_period': by_period,
            'positive_maps': positives, 'positive_small_transcript_events': sampled_events,
            'wrap_and_period_plus_one_negative_controls': 'PASS',
            'plant_seed': 2026100807, 'visible_83_cycle_encoders': 12,
            'positive_83_cycle_transcript_events': plant_events,
            'scope': 'Exhaustive map/image equivalence plus visible forward-encoder controls; no key-recovery or blinding claim.'}


def run():
    protocol = json.loads(PROTOCOL.read_text(encoding='utf-8'))
    assert protocol['source_sha256'] == sha(Path(__file__))
    checked = controls()
    assert sha(INPUT) == INPUT_SHA
    rows = json.loads(INPUT.read_text(encoding='utf-8'))['body_rows']
    assert len(rows) == 8 and all(len(r) == 2 for r in rows)
    assert [r[0] for r in rows] == NAMES and [len(r[1]) for r in rows] == LENGTHS
    assert all(type(c) is int and 0 <= c < 83 for _, body in rows for c in body)
    bodies = [{'body': name, 'witnesses': witnesses(body, PERIOD)} for name, body in rows]
    count = sum(len(b['witnesses']) for b in bodies)
    return {'status': 'REJECTED' if count else 'NOT_REJECTED',
            'period': PERIOD, 'source_sha256': sha(Path(__file__)),
            'protocol_sha256': sha(PROTOCOL), 'input_sha256': INPUT_SHA,
            'controls': checked, 'body_witness_count': count, 'bodies': bodies,
            'family': 'Position-only deterministic output maps of period83, arbitrary within-body phase origin and maps per body, every plaintext word legal, universal prohibition of adjacent equal outputs across the phase cycle. Injectivity is not required.',
            'limits': 'A no-repeat sample does not prove universal no-repeat. Restricted input grammars, feedback, nonperiodic schedules or periods not dividing83 are outside this rejection. Without the universal premise, this result excludes no periodic encoder. No raw ninth input, key, plaintext or new checksum explanation.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--controls-only', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    if not args.controls_only and args.output is None:
        parser.error('--output required for actual input')
    if args.output is not None and args.output.exists():
        parser.error('refusing to overwrite evidence')
    result = controls() if args.controls_only else run()
    if args.output is not None:
        with args.output.open('x', encoding='utf-8', newline='\n') as f:
            json.dump(result, f, indent=2)
            f.write('\n')
    print(json.dumps(result, indent=2))
