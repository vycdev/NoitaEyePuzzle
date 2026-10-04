"""Synthetic-only oracle for the optional COPY_PREVIOUS_CHARACTER screen.

No reference, Eye, result, or RAW file is opened. The oracle enumerates NONE
and each present label as an opcode, then decodes left-to-right with its own
ordinary-character map. It does not use the optimized equality-group shortcut.

Proof: every non-opcode label must have constant aligned characters. Thus two
nonconstant groups are impossible; one forces that group to be COPY and its
every occurrence must copy a preceding in-window character. With no bad group,
the stationary map is already a witness. Consecutive COPYs are handled by the
same sequential decoder, and reversal is evaluated anew in reversed positions.
"""
from itertools import product
import json

import copy_operator_source_screen as screen


def oracle(cipher, window):
    if len(cipher) != len(window):
        raise ValueError('one candidate character per cipher position required')
    witnesses = {}
    for opcode in (None, *sorted(set(cipher))):
        ordinary, previous = {}, None
        for label, target in zip(cipher, window):
            if label == opcode:
                if previous is None:
                    break
                emitted = previous
            else:
                if label not in ordinary:
                    ordinary[label] = target
                emitted = ordinary[label]
            if emitted != target:
                break
            previous = emitted
        else:
            witnesses[opcode] = ordinary
    return witnesses


def check_at(cipher, window, prefix='A'):
    positions, pairs = screen.prepared(cipher)
    expected = oracle(cipher, window)
    actual, opcode = screen.classify_at(positions, pairs, prefix + window + '?', len(prefix))
    assert type(actual) is bool
    assert actual == bool(expected), (cipher, window, expected, actual, opcode)
    if actual:
        canonical = None if None in expected else next(iter(expected))
        assert opcode == canonical and opcode in expected
    else:
        assert opcode is None
    return actual, opcode


def check_scan(cipher, source):
    eligible = max(0, len(source) - len(cipher) + 1)
    expected = []
    stationary = copy = 0
    for at in range(eligible):
        window = source[at:at + len(cipher)]
        witnesses = oracle(cipher, window)
        if not witnesses:
            continue
        opcode = None if None in witnesses else next(iter(witnesses))
        stationary += opcode is None
        copy += opcode is not None
        expected.append({'offset_codepoints': at, 'text': window,
                         'required_copy_label': opcode,
                         'ordinary_mapping': {str(k): v for k, v in witnesses[opcode].items()}})
    actual = screen.scan(cipher, source)
    assert actual['offsets_scanned'] == eligible
    assert actual['equality_pair_count'] == len(cipher) - len(set(cipher))
    assert actual['stationary_survivors'] == stationary
    assert actual['copy_required_survivors'] == copy
    assert actual['full_survivors'] == len(expected)
    assert actual['examples'] == expected[:3], (cipher, source, actual, expected[:3])


def main():
    fixtures = (
        ('stationary', (0, 1, 0, 1), 'ABAB', (True, None)),
        ('many_to_one', (0, 1, 0, 1), 'AAAA', (True, None)),
        ('copy_only', (0, 2, 1, 2), 'AABB', (True, 2)),
        ('not_previous', (0, 2, 1, 2), 'ABBA', (False, None)),
        ('two_copy_labels', (0, 2, 1, 2, 0, 3, 1, 3), 'AABBAABB', (False, None)),
        ('no_external_seed', (2, 0, 2, 1, 2), 'AAABB', (False, None)),
        ('consecutive_copy', (0, 2, 2, 1, 2, 2), 'AAABBB', (True, 2)),
        ('broken_copy_run', (0, 2, 2, 1, 2, 2), 'AABBBB', (False, None)),
        ('reverse_only_forward', (2, 1, 2, 0), 'AABB', (False, None)),
        ('reverse_only_reversed', (0, 2, 1, 2), 'AABB', (True, 2)),
        ('highest_label', (0, 82, 1, 82), 'AABB', (True, 82)),
        ('unicode_characters', (0, 2, 1, 2), '\u00c5\u00c5\u00d6\u00d6', (True, 2)),
        ('space_is_a_character', (0, 2, 1, 2), '  AA', (True, 2)),
        ('zero_label_is_opcode', (1, 0, 2, 0), 'AABB', (True, 0)),
        ('first_label_stationary', (2, 0, 2, 1, 2), 'AAAAA', (True, None)),
    )
    for name, cipher, window, expected in fixtures:
        assert check_at(cipher, window) == expected, name
        check_scan(cipher, window)
    try:
        screen.prepared(())
    except ValueError:
        pass
    else:
        raise AssertionError('empty cipher outside screen domain')

    equal_length_pairs = 0
    for length in range(1, 7):
        for cipher in product(range(3), repeat=length):
            for chars in product('AB', repeat=length):
                check_at(cipher, ''.join(chars))
                equal_length_pairs += 1
    assert equal_length_pairs == 55986

    offset_cases = 0
    for length in range(1, 5):
        for cipher in product(range(3), repeat=length):
            for source_length in range(7):
                for chars in product('AB', repeat=source_length):
                    check_scan(cipher, ''.join(chars))
                    offset_cases += 1
    assert offset_cases == 15240
    # The only survivor is the final eligible offset. An outside predecessor
    # must not supply a seed to an opcode at relative window position zero.
    check_scan((0, 2, 1, 2), 'XAABB')
    check_scan((2, 0, 2, 1, 2), 'AAAABB')
    print(json.dumps({'status': 'PASS_INDEPENDENT_COPY_ENUMERATION',
                      'equal_length_pairs': equal_length_pairs,
                      'offset_cases': offset_cases, 'literal_fixtures': len(fixtures),
                      'additional_offset_cases': 2,
                      'RAW_or_reference_or_result_files_read': False}, sort_keys=True))


if __name__ == '__main__':
    main()
