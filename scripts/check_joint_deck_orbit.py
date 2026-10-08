"""Apply the existing whole-family orbit bound to the frozen two-trailer model."""
import argparse
import hashlib
import json
import random
from pathlib import Path

from deck_orbit_bound import cycle_bound, encode, hold_orbit, repeat_witnesses

ROOT = Path(__file__).resolve().parents[1]
INPUT = ROOT / 'results/coordinate_order_eye_v1/REPRESENTATION.json'
INPUT_SHA = '45128c58c7477f781d61b632fe66d7f71876fa3b5321947d2fb0ae03694b9dd3'
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119]
SIZE, HOLD, PARK, ALPHABET_SIZE = 83, 82, 41, 27


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def controls():
    rng = random.Random(831010827)
    cases = 0
    for length in range(1, SIZE + 1):
        others = [i for i in range(SIZE) if i not in (HOLD, PARK)]
        rng.shuffle(others)
        orbit = [HOLD] if length == 1 else [HOLD, PARK, *others[:length - 2]]
        forward = list(range(SIZE))
        for a, b in zip(orbit, orbit[1:] + orbit[:1]):
            forward[a] = b
        rest = [i for i in range(SIZE) if i not in orbit]
        shuffled = rest.copy()
        rng.shuffle(shuffled)
        for a, b in zip(rest, shuffled):
            forward[a] = b
        assert len(hold_orbit(forward, HOLD)) == length
        assert length == 1 or forward[HOLD] == PARK
        seqs, texts = {}, {}
        for m in range(2):
            initial = list(range(SIZE))
            rng.shuffle(initial)
            plaintext = [rng.randrange(ALPHABET_SIZE) for _ in range(300)]
            body = encode(plaintext, forward, HOLD, initial)
            framed = [rng.randrange(SIZE), *body, rng.randrange(SIZE), rng.randrange(SIZE)]
            # Marker-free representation contains body plus two literal trailers.
            marker_free = framed[1:]
            assert marker_free[:-2] == body == framed[1:-2]
            seqs[str(m)], texts[str(m)] = marker_free[:-2], plaintext
        for gap, witnesses in repeat_witnesses(seqs).items():
            assert gap != length
            if gap < length:
                for w in witnesses:
                    assert texts[w['message']][w['current']] == orbit[gap]
        row = cycle_bound(seqs, SIZE)['candidates'][length - 1]
        assert not row['impossible_for_any_codebook']
        assert row['common_plaintext_coordinate_count_at_least'] <= ALPHABET_SIZE
        cases += 1
    bad = cycle_bound({'fixture': [0, 1, 0]}, 3)['candidates'][1]
    assert bad['impossible_for_any_codebook']
    return {'planted_hold_cycles': cases, 'records_per_cycle': 2, 'plaintext_symbols_per_record': 300,
            'common_alphabet_size': ALPHABET_SIZE, 'all_true_cycles_survive': True,
            'moving_cases_force_F82_equals41': 82, 'fixed_hold_separate_control_survives': True,
            'framing_crop_and_actual_return_coordinates_checked': True, 'gap2_two_cycle_rejects': True}


def extract_bodies(value, path='$'):
    """Schema-bounded extraction; fail closed unless exactly the pinned eight match."""
    found = []
    if isinstance(value, list) and 95 <= len(value) <= 140 and all(type(x) is int for x in value):
        found.append((path, value))
    elif isinstance(value, dict):
        for k, v in value.items():
            found.extend(extract_bodies(v, path + '.' + k))
    elif isinstance(value, list):
        for i, v in enumerate(value):
            found.extend(extract_bodies(v, f'{path}[{i}]'))
    return found


def run():
    checked = controls()  # Complete controls before opening actual packet.
    assert sha(INPUT) == INPUT_SHA
    found = extract_bodies(json.loads(INPUT.read_text(encoding='utf-8')))
    assert [len(seq) for _, seq in found] == LENGTHS, 'unexpected representation schema; stop'
    assert all(0 <= x < SIZE for _, seq in found for x in seq)
    cores = {name: seq[:-2] for name, seq in found}
    audit = cycle_bound(cores, SIZE)
    gaps = repeat_witnesses(cores)
    rows = [{'cycle_length': x['hold_cycle_length'],
             'forbidden_period_return': x['impossible_for_any_codebook'],
             'minimum_common_ranks': x['common_plaintext_coordinate_count_at_least']}
            for x in audit['candidates']]
    survivors = [r['cycle_length'] for r in rows if r['cycle_length'] >= 2
                 and not r['forbidden_period_return'] and r['minimum_common_ranks'] <= ALPHABET_SIZE]
    compact_witnesses = [dict(gaps[d][0], gap=d) for d in gaps if d <= SIZE]
    return {'status': 'JOINT_TWO_TRAILER_FAMILY_REJECTED' if not survivors else 'ORBIT_BOUND_COMPATIBLE_ONLY',
            'source_sha256': sha(Path(__file__)), 'bound_source_sha256': sha(ROOT / 'scripts/deck_orbit_bound.py'),
            'input_path': INPUT.relative_to(ROOT).as_posix(), 'input_sha256': INPUT_SHA,
            'input_scope': 'Existing first-eight marker-omitted representation only; final two labels removed as declared literal trailers. No ninth body or actual-key recovery.',
            'controls': checked, 'core_lengths': {name: len(seq) for name, seq in cores.items()},
            'observed_consecutive_return_distances': list(gaps),
            'witnesses_with_core_zero_based_indices': compact_witnesses,
            'cycle_bounds': rows, 'surviving_moving_hold_cycles_with_27_ranks': survivors,
            'unrestricted_moving_hold_rank_lower_bound': audit['moving_hold_alphabet_lower_bound'],
            'fixed_hold_rule': 'L=1 is incompatible with frozen B[41]=82 because F=B^-1 sends82 to41.',
            'scope': 'All common 83-position forward permutations F, forbidden holds h, common rank alphabets of size<=27, and arbitrary independent initial decks under the exact marker/core/two-trailer framing. The prototype additionally has F82=41, so its hold moves.',
            'limits': 'This applies an existing theorem to the new framing; no new theorem or community-first claim. Different trailer locations/counts, within-body resets, changing shuffles/holds or per-message rank sets are outside the tested family. Marker updates before a body only change its allowed arbitrary initial deck and do not evade the bound. Larger codebooks are subject to the recorded lower bound, not universally excluded.'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    result = run()
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8', newline='\n')
    print(json.dumps({k: result[k] for k in ['status', 'controls', 'core_lengths',
          'surviving_moving_hold_cycles_with_27_ranks', 'unrestricted_moving_hold_rank_lower_bound']}, indent=2))
