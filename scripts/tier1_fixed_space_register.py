"""109: exact dedicated-SPACE-register masks; no unknown-key fitting."""
import argparse
from collections import Counter
import datetime as dt
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import unicodedata

ROOT = Path(__file__).resolve().parents[1]
DEFAULT = 'results/tier1_fixed_space_register_20261016'
NOTE = 'notes/FIXED_SPACE_REGISTER_20261016.md'
WIRE = 'data/derived/messages.json'
SOURCE = 'data/reference_texts/kalevala_finnish_pg7000.txt'
PINS = {WIRE: (834847, 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'),
        SOURCE: (658382, '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631')}
ALPHABETS = ['ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?']


def utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()


def guard(out):
    if out == (ROOT/DEFAULT).resolve():
        assert dt.datetime.now(dt.timezone.utc) < dt.datetime(2026, 10, 16, 19, 45, tzinfo=dt.timezone.utc)


def enc(obj):
    return (json.dumps(obj, ensure_ascii=True, indent=2, sort_keys=True)+'\n').encode('utf8')


def save(path, obj):
    assert not path.exists(), f'Immutable receipt exists: {path}'
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(enc(obj))


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def pin(path):
    b = path.read_bytes()
    return {'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}


def pinned(rel):
    b = (ROOT/rel).read_bytes()
    assert (len(b), hashlib.sha256(b).hexdigest()) == PINS[rel], rel
    return b


def infer_mask(cipher, stored, head):
    assert stored != head
    mask = 0
    for t, emitted in enumerate(cipher):
        if emitted == stored:
            mask |= 1 << t
            stored = head
        head = emitted
    return mask


def accepts(mask, cipher, stored, head):
    # Independent fixed-mask register simulation, including forbidden emissions.
    if stored == head:
        return False
    for t, emitted in enumerate(cipher):
        chosen = bool(mask & (1 << t))
        if chosen:
            if emitted != stored:
                return False
            old = head
            head = stored
            stored = old
        else:
            if emitted == stored:
                return False
            head = emitted
    return True


def all_masks(cipher, size):
    grouped = {}
    for stored in range(size):
        for head in range(size):
            if stored != head:
                mask = infer_mask(cipher, stored, head)
                assert accepts(mask, cipher, stored, head)
                grouped.setdefault(mask, []).append([stored, head])
    return grouped


def encrypt(values, deck, q, scatter=False):
    current = deck[:]
    wire, states = [], []
    inv = [q.index(i) for i in range(len(q))]
    for value in values:
        rank = value+1
        emitted = current[rank]
        changed = current[:]
        changed[0], changed[rank] = changed[rank], changed[0]
        if scatter:
            current = [None]*len(q)
            for source, destination in enumerate(inv):
                current[destination] = changed[source]
        else:
            current = [changed[source] for source in q]
        assert current[0] == emitted
        wire.append(emitted)
        states.append(current)
    return wire, states


def literal_mask(values, space):
    return sum(1 << t for t, value in enumerate(values) if value == space)


def controls(out):
    guard(out)
    assert not (out/'CONTROL.json').exists()
    g = out/'generated'
    g.mkdir(parents=True, exist_ok=True)
    (g/'EXECUTED_SOURCE.py').write_bytes(Path(__file__).read_bytes())
    (g/'SPECIFICATION_AT_START.md').write_bytes((ROOT/NOTE).read_bytes())
    rows, fixtures = [], []
    events = 0
    for j, alphabet in enumerate(ALPHABETS):
        rng = random.Random(10900+j)
        deck = list(range(83))
        rng.shuffle(deck)
        space = alphabet.index(' ')
        fixed = {0, space+1}
        free = [i for i in range(83) if i not in fixed]
        moved = free[:]
        rng.shuffle(moved)
        q = list(range(83))
        for slot, source in zip(free, moved):
            q[slot] = source
        english = 'THE EYES CAN SEE THE LIGHT AND THE WORDS OF THE OLD WORLD '
        finnish = 'VAKA VANHA V\u00c4IN\u00c4M\u00d6INEN LAULAA SANAT JA ETSII SAMPOA '
        phrase = english if j % 2 == 0 else finnish
        text = (['', ' ', '  ', ''][j]+phrase*3)[:97]+' '
        assert len(text) == 98 and set(text) <= set(alphabet)
        values = [alphabet.index(ch) for ch in text]
        wire, states = encrypt(values, deck, q)
        independent, checked_states = encrypt(values, deck, q, True)
        assert wire == independent and states == checked_states
        assert all(a != b for a, b in zip(wire, wire[1:]))
        stored, head = deck[space+1], deck[0]
        mask = infer_mask(wire, stored, head)
        assert mask == literal_mask(values, space) and accepts(mask, wire, stored, head)
        assert mask in all_masks(wire, 83)
        changed_mask = mask ^ (1 << 4)
        assert not accepts(changed_mask, wire, stored, head)
        rows.append({'inventory': alphabet, 'seed': 10900+j, 'events': 98,
                     'leading_spaces': len(text)-len(text.lstrip()), 'trailing_space': True,
                     'space_count': text.count(' '), 'exact_mask': str(mask), 'given_initial_pair': [stored, head]})
        fixtures.append({'text': text, 'deck': deck, 'Q': q, 'cipher': wire})
        events += len(values)
    # Exhaust every four-card deck, both tail shuffles, all3^6 plaintexts.
    tiny_encoders = 0
    for deck in itertools.permutations(range(4)):
        for q in ([0, 1, 2, 3], [0, 2, 1, 3]):
            for word in itertools.product(range(3), repeat=6):
                wire, _ = encrypt(word, list(deck), q)
                assert infer_mask(wire, deck[3], deck[0]) == literal_mask(word, 2)
                tiny_encoders += 1
    assert tiny_encoders == 34992
    # Independently enumerate all masks for every5-event3-label no-repeat stream.
    mask_checks = streams = 0
    for wire in itertools.product(range(3), repeat=5):
        if any(a == b for a, b in zip(wire, wire[1:])):
            continue
        streams += 1
        for stored, head in itertools.permutations(range(3), 2):
            observed = [mask for mask in range(1 << 5) if accepts(mask, wire, stored, head)]
            assert observed == [infer_mask(wire, stored, head)]
            mask_checks += 1 << 5
    assert streams == 48 and mask_checks == 9216
    (g/'PUBLIC_CONTROLS.json.gz').write_bytes(gzip.compress(enc(fixtures), mtime=0))
    save(out/'CONTROL.json', {'status': 'PASS', 'time_utc': utc(), 'source': pin(Path(__file__)),
        'before_Eye_and_source': True, 'public_cases': rows, 'public_state_events': events,
        'tiny_encoder_cases': tiny_encoders, 'tiny_no_repeat_streams': streams,
        'exhaustive_mask_checks': mask_checks, 'changed_mask_rejections': 4,
        'full_key_recovery_credit': 0, 'gates': 'Exact invariant/implementation, not optimizer calibration.'})
    print(json.dumps({'status': 'PASS', 'public_events': events, 'tiny_encoders': tiny_encoders, 'mask_checks': mask_checks}))


def actual(out):
    guard(out)
    assert load(out/'CONTROL.json')['source'] == pin(Path(__file__))
    assert not (out/'ACTUAL_STARTED.json').exists()
    save(out/'ACTUAL_STARTED.json', {'time_utc': utc(), 'source': pin(Path(__file__)), 'exact_input_pins': PINS,
        'framing': 'c0 discarded; c1 event0; header15 carries; common initial register pair.',
        'all_nine_exposed': True, 'no_fitting': True})
    started = time.monotonic()
    doc = json.loads(pinned(WIRE))
    cipher = doc['messages']['east1']['values'][1:]
    assert len(cipher) == 98 and all(a != b for a, b in zip(cipher, cipher[1:]))
    known_all83 = {v for m in doc['messages'].values() for v in m['values'][1:]}
    assert known_all83 == set(range(83))
    masks = all_masks(cipher, 83)
    assert sum(map(len, masks.values())) == 6806
    upper = unicodedata.normalize('NFC', pinned(SOURCE).decode('utf8')).upper()
    letters = set(ALPHABETS[1][:-1])
    source = ' '.join(''.join(ch if ch in letters else ' ' for ch in upper).split())
    assert len(source) == 539802
    width = 98
    total = len(source)-width+1
    assert total == 539705
    current = sum(1 << t for t, ch in enumerate(source[:width]) if ch == ' ')
    matches = []
    counts = Counter()
    mask_sizes = Counter(mask.bit_count() for mask in masks)
    for offset in range(total):
        count = current.bit_count()
        counts[count] += 1
        if current in masks:
            matches.append({'offset': offset, 'mask': str(current), 'initial_pairs': masks[current]})
        if offset+width < len(source):
            current = (current >> 1) | ((1 << (width-1)) if source[offset+width] == ' ' else 0)
        if offset % 65536 == 0:
            guard(out)
    # Fixed arithmetic checkpoints independently rebuild the source bit pattern.
    for j in range(256):
        offset = j*(total-1)//255
        brute = sum(1 << t for t, ch in enumerate(source[offset:offset+width]) if ch == ' ')
        assert (brute in masks) == any(row['offset'] == offset for row in matches)
    g = out/'generated'
    save(g/'MASKS.json', [{'mask': str(mask), 'space_positions_c_index': [t+1 for t in range(width) if mask & (1 << t)],
                         'initial_pairs': pairs} for mask, pairs in sorted(masks.items())])
    save(g/'MATCHES.json', matches)
    save(out/'RESULT.json', {'status': 'NOTHING' if not matches else 'UNCLEAR_COMPATIBILITY_ONLY',
        'time_utc': utc(), 'elapsed_seconds': time.monotonic()-started, 'source': pin(Path(__file__)),
        'initial_partial_pairs': 6806, 'distinct_E1_SPACE_masks': len(masks),
        'mask_SPACE_count_histogram': dict(sorted(mask_sizes.items())),
        'normalized_source_length': len(source), 'normalized_UTF8_SHA256': hashlib.sha256(source.encode()).hexdigest(),
        'source_windows_visited': total, 'source_windows_total': total, 'source_window_SPACE_histogram': dict(sorted(counts.items())),
        'compatible_windows': len(matches), 'L_new_trials': 0,
        'L_allnine_common_deck_capacity_precluded': True, 'existing_all83_union_reconfirmed': True,
        'brute_mask_checkpoint_checks': 256, 'full_keys': 0, 'decoded_characters': 0,
        'scope': 'Fixed SPACE register family plus unchanged PG7000 S98/c1 framing, ANY initial deck/other ranks/Q_t fixing0/SPACE.',
        'not_claimed': ['general GAK exclusion', 'SPACE always fixed', 'source identity', 'full mask sufficiency for a GAK key',
                        'same plaintext from ciphertext equalities', 'blind key recovery'], 'input_pins': PINS})
    print(json.dumps({'masks': len(masks), 'mask_sizes': dict(sorted(mask_sizes.items())),
                      'windows': total, 'compatible': len(matches), 'elapsed': time.monotonic()-started}))


def manifest(out):
    assert load(out/'CONTROL.json')['source'] == pin(Path(__file__)) == load(out/'RESULT.json')['source']
    files = ['CONTROL.json', 'ACTUAL_STARTED.json', 'RESULT.json', 'generated/EXECUTED_SOURCE.py',
             'generated/SPECIFICATION_AT_START.md', 'generated/PUBLIC_CONTROLS.json.gz',
             'generated/MASKS.json', 'generated/MATCHES.json']
    save(out/'MANIFEST.json', {'source': {'path': str(Path(__file__).relative_to(ROOT)), **pin(Path(__file__))},
        'files': {name: pin(out/name) for name in files}, 'dependencies': 'Python3 standard library',
        'public_random_seeds': [10900, 10901, 10902, 10903],
        'regeneration': [f'python scripts/tier1_fixed_space_register.py {mode} --out {DEFAULT}/generated/reproduction'
                         for mode in ['controls', 'actual', 'manifest']],
        'receipt_timestamps_and_elapsed_not_deterministic': True})
    print('Manifest saved')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=['controls', 'actual', 'manifest'])
    parser.add_argument('--out', default=DEFAULT)
    args = parser.parse_args()
    out = (ROOT/args.out).resolve()
    assert out == (ROOT/DEFAULT).resolve() or out.is_relative_to((ROOT/DEFAULT/'generated').resolve())
    {'controls': controls, 'actual': actual, 'manifest': manifest}[args.mode](out)
