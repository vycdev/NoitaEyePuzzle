#!/usr/bin/env python3
"""Screen28 stage1: arbitrary inverse-deck letter cuts, all affine initial books.

Deterministic codebook-size precondition. No plaintext source access in stage1.
If support passes, a separate declared stage2 must learn crib cut mappings.
"""
import argparse
import collections
import gzip
import hashlib
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_inverse_free_cuts_20261015'
MESSAGE_PATH = 'data/derived/messages.json'
MESSAGE_SHA = 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'
J = [0] + [pow(i, -1, 83) for i in range(1, 83)]
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ',
             'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?',
             'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ\u00c5\u00c4\u00d6 .,!?'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S UTC', time.gmtime())


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def encrypt(text, book, slope, rho):
    deck, result = [(slope * i + rho) % 83 for i in range(83)], []
    for ch in text:
        cut = book[ch]
        result.append(deck[cut])
        deck = [deck[(cut + J[i]) % 83] for i in range(83)]
    return result


def position_oracle(cipher, slope, rho):
    inv = pow(slope, -1, 83)
    positions = {card: ((card - rho) * inv) % 83 for card in range(83)}
    result = []
    for card in cipher:
        cut = positions[card]
        result.append(cut)
        positions = {c: J[(p - cut) % 83] for c, p in positions.items()}
    return result


def baseline_later(cipher):
    deck, cuts = [(cipher[0] + J[i]) % 83 for i in range(83)], []
    for card in cipher[1:]:
        cut = deck.index(card)
        cuts.append(cut)
        deck = [deck[(cut + J[i]) % 83] for i in range(83)]
    return cuts


def slope_cuts(later, slope):
    inv = pow(slope, -1, 83)
    # later[0] is textindex1, the second text event.
    return [cut * (slope if k % 2 == 0 else inv) % 83 for k, cut in enumerate(later)]


def controls():
    assertions, fixtures = 0, []

    def check(condition):
        nonlocal assertions
        assert condition
        assertions += 1

    check(sorted(J) == list(range(83)) and J[0] == 0)
    check(all(J[J[i]] == i for i in range(83)))
    check(all(i * J[i] % 83 == 1 for i in range(1, 83)))
    for seed, (aid, alphabet) in enumerate(ALPHABETS.items(), 28):
        random_source = random.Random(seed)
        book = dict(zip(alphabet, random_source.sample(range(1, 83), len(alphabet))))
        slope, rho = 1 + seed % 82, (seed * 17) % 83
        text = alphabet + alphabet + ('THE EYES ARE OPEN' if aid.startswith('EN') else 'KOLME SILM\u00c4\u00c4')
        cipher = encrypt(text, book, slope, rho)
        expected = [book[ch] for ch in text]
        check(position_oracle(cipher, slope, rho) == expected)
        inverse_book = {b: ch for ch, b in book.items()}
        check(''.join(inverse_book[b] for b in expected) == text)
        later = baseline_later(cipher)
        check(slope_cuts(later, slope) == expected[1:])
        check(set(slope_cuts(later, slope)) == set(book.values()))
        for test_slope in range(1, 83):
            target = slope_cuts(later, test_slope)
            check(target == position_oracle(cipher, test_slope, 0)[1:])
            check(target == position_oracle(cipher, test_slope, 71)[1:])
            check(len(set(target)) == len(set(slope_cuts(later, 83 - test_slope))))
        for test_rho in range(83):
            check(later == position_oracle(cipher, 1, test_rho)[1:])
        fixtures.append({'alphabet': aid, 'book': book, 'slope': slope, 'rho': rho,
                         'text': text, 'ciphertext': cipher, 'later_cut_support': len(set(expected[1:]))})
    # First cut0 is legal and may not be removed; later0 repeats output.
    book = {'A': 0, 'B': 3, 'C': 10}
    cipher = encrypt('ABC', book, 7, 19)
    check(position_oracle(cipher, 7, 19) == [0, 3, 10])
    check(baseline_later(cipher) == position_oracle(cipher, 1, 0)[1:])
    repeated = encrypt('BA', book, 7, 19)
    check(repeated[0] == repeated[1] and baseline_later(repeated) == [0])
    return {'status': 'PASS', 'time': now(), 'assertions': assertions,
            'public_fixtures': fixtures,
            'scope': 'public implementation/parity/card-position controls; no blind fitted-key gate credit'}


def actual(out):
    out.mkdir(parents=True, exist_ok=True)
    assert not (out / 'ACTUAL_STARTED.json').exists(), 'Fresh output path required'
    save(out / 'CONTROLS.json', controls())  # Before canonical input access.
    raw = (ROOT / MESSAGE_PATH).read_bytes()
    assert sha(raw) == MESSAGE_SHA
    messages = json.loads(raw)['messages']
    cipher = {name: messages[name]['values'][1:] for name in NAMES}
    assert tuple(len(messages[n]['values']) for n in NAMES) == (99, 103, 118, 102, 137, 124, 119, 120, 114)
    assert all(type(c) is int and 0 <= c < 83 for seq in cipher.values() for c in seq)
    assert all(x != y for seq in cipher.values() for x, y in zip(seq, seq[1:]))
    generated = out / 'generated'
    generated.mkdir(exist_ok=True)
    source = Path(__file__).read_bytes()
    (generated / 'SOURCE_SNAPSHOT.py').write_bytes(source)
    save(out / 'INPUTS.json', [{'path': MESSAGE_PATH, 'size': len(raw), 'SHA256': MESSAGE_SHA}])
    save(out / 'ACTUAL_STARTED.json', {'time': now(), 'source_SHA256': sha(source)})
    began, summaries, support_rows = time.monotonic(), [], []
    with gzip.open(generated / 'BASELINE_LATER_CUTS.jsonl.gz', 'wt', encoding='utf-8', newline='\n') as stream:
        for name, seq in cipher.items():
            later = baseline_later(seq)
            assert len(later) == len(seq) - 1 and 0 not in later
            stream.write(json.dumps({'message': name, 'text_start_canonical': 1,
                                     'first_cut': 'depends_on_s_and_rho', 'later_cuts': later}) + '\n')
            rows = []
            for slope in range(1, 83):
                cuts = slope_cuts(later, slope)
                support = sorted(set(cuts))
                rows.append({'message': name, 'slope': slope, 'later_events': len(later),
                             'later_cut_support': support, 'count': len(support)})
            support_rows.extend(rows)
            minimum = min(r['count'] for r in rows)
            summaries.append({'message': name, 'later_events': len(later),
                              'odd_event_support_s1': len(set(later[::2])),
                              'even_event_support_s1': len(set(later[1::2])),
                              'minimum_later_support': minimum,
                              'maximum_later_support': max(r['count'] for r in rows),
                              'minimum_slopes': [r['slope'] for r in rows if r['count'] == minimum],
                              'compatible_slopes_by_inventory': {
                                  aid: [r['slope'] for r in rows if r['count'] <= len(alphabet)]
                                  for aid, alphabet in ALPHABETS.items()}})
    save(generated / 'SUPPORT_ROWS.json', support_rows)
    obstructed = {aid: [r['message'] for r in summaries if r['minimum_later_support'] > len(alphabet)]
                  for aid, alphabet in ALPHABETS.items()}
    result = {'status': 'NOTHING_SUPPORT_OBSTRUCTION' if all(obstructed.values()) else 'CONTINUE_CRIB_STAGE',
              'time': now(), 'elapsed_seconds': time.monotonic() - began,
              'model': 'J inverse/zero; emitD[b_p]; gatherD[b_p+J(i)]; arbitrary injective letter cuts',
              'frame': 'c0 metadata; c1 text; header15 carries; independent affine s/rho books allowed per message',
              'messages': summaries, 'obstructed_messages_by_inventory': obstructed,
              'actual_trajectories': 9, 'slope_support_rows': len(support_rows),
              'initial_slope_rho_pairs_per_message_covered': 82 * 83,
              'later_events_total': sum(r['later_events'] for r in summaries),
              'actual_crib_source_files_read': 0, 'actual_crib_trials': 0,
              'actual_plaintext_outputs': 0, 'ordinary_plaintext_reencryptions': 0,
              'limits': 'Affine initial card books only, fixed inverse action and plaintext-cut model/frame. '
                        'No arbitrary-permutation-initialized inverse/GAK exclusion. First events may add support.'}
    save(out / 'RESULT.json', result)
    source_path = Path(__file__).resolve().relative_to(ROOT).as_posix()
    save(out / 'MANIFEST.json', {'source': {'path': source_path, 'size': len(source), 'SHA256': sha(source)},
        'artifacts': [{'path': p.relative_to(out).as_posix(), 'size': p.stat().st_size, 'SHA256': sha(p.read_bytes())}
                      for p in sorted(out.rglob('*')) if p.is_file()],
        'dependencies': 'Python3.12 standard library; one exact canonical input pin',
        'regeneration': f'python {source_path} actual --out results/tier1_inverse_free_cuts_20261015/generated/reproduction',
        'note': 'Fresh output path; ignored generated trajectory/source snapshot. gzip timestamps vary, decoded JSONL deterministic.'})
    print(json.dumps(result, ensure_ascii=True, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('controls', 'actual'))
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    if args.mode == 'controls':
        print(json.dumps(controls(), ensure_ascii=True, indent=2))
    else:
        actual(args.out)
