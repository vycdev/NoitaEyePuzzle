"""Repair the EN0 packet pointer receipt and independently replay retained practice results."""
from dataclasses import replace
from pathlib import Path

from bg1535_run import case_from
from cl1466_engine import load_case
from cr1413_common import recipe
from cr1413_prepare import source_corpus
from ct1544_worker import matches
import ct1544_run as task
from ds1484_packets import replay
from lf1458_family import make_context
from sc1409_replay_io import native_input, pin, read, text_hash, verify


def recover_en0_pointer(spec):
    """Rebuild the English packet from the original pinned source, seeds and answer."""
    label = 'en0-360'
    old, control = spec['labels'][label], spec['labels'][task.SHUFFLE]
    for field in ('packet', 'root', 'prefix'):
        assert old[field] == control[field]
        verify(control[field])
    plant = spec['plants']['en0']
    book = {'body': plant['local_body']}
    verify(book['body'])
    env = recipe()
    text, provenance = env['source'](source_corpus(book), plant['seeds']['text'], 'P')
    assert provenance == plant['provenance']
    readers = list(task.harness.READERS)
    ring = make_context(readers)
    key, attempts = ring['keygen'](plant['seeds']['key'], 29)
    assert attempts == plant['row_rejections']
    assert dict(key, plaintext=text) == read(verify(plant['answer'])['path'])
    cipher = ring['encrypt'](text, key, 29)
    assert text_hash(cipher) == plant['ciphertext_sha256']
    crib = task.known_mask(text, spec['prefixes']['360'])
    case = case_from(dict(language='en', ciphertext=cipher, crib=crib, readers=readers),
                     Path('generated/ag1539/assets'))
    packet, prefix, root = task.input_files(label)
    regenerated = task.WORK / 'tmp/en0-360.audit.txt'
    native_input(case, regenerated, 1200)
    assert regenerated.read_bytes() == packet.read_bytes()
    assert prefix.read_bytes() == Path(control['prefix']['path']).read_bytes()
    assert read(root)['root_domains'] == read(control['root']['path'])['root_domains']
    replay(case.packet(), dict(key, plaintext=text))
    repaired = dict(old, packet=pin(packet), prefix=pin(prefix), root=pin(root))
    # The timed children used fixed paths from input_files, not these manifest rows.
    for stage in (1, 2):
        for row in read(task.OUT / f'STAGE{stage}.json')['runs'].values():
            if row['label'] == label:
                assert str(packet) in row['timing']['command'] and str(root) in row['timing']['command']
    task.checkpoint('MANIFEST_CORRECTION', status='PASS', original=pin(task.INPUTS), label=label,
                    incorrect_row=old, corrected_row=repaired, plant_ciphertext_sha256=text_hash(cipher),
                    packet_byte_identical_to_regeneration=True, same_prefix_input_and_root_domains_as_shuffle=True,
                    cause='The two manifest entries held one dictionary, so adding shuffle pins overwrote EN0-360 pins.',
                    scope='The freeze is preserved. The source, seeds and plant ciphertext hash were always pinned. '
                          'The archived commands and replay audit use the distinct English packet and root. '
                          'The runner now makes an independent metadata row and checks each pin path.')
    return dict(spec, labels=spec['labels'] | {label: repaired})


def audit():
    task.configure()
    spec = recover_en0_pointer(read(task.INPUTS))
    groups = read(verify(spec['tie_map'])['path'])['nonsingleton_classes']
    plans = {1: ('STAGE1_INITIAL_SEAL',), 2: ('STAGE2_PLANTS_SEAL', 'STAGE2_NULL_SEAL'), 3: ('STAGE3_SEQ_SEAL',)}
    checked = {}
    for stage, seals in plans.items():
        rows = read(task.OUT / f'STAGE{stage}.json')['runs']
        sealed = {name: row for path in seals for name, row in read(task.OUT / f'{path}.json').items()}
        assert set(sealed) == set(rows)
        for name, row in rows.items():
            label = row['label']
            packet = Path(verify(spec['labels'][label]['packet'])['path'])
            assert packet == task.input_files(label)[0]
            cert = verify(row['certificate_file'])
            case = load_case(packet)
            target = None
            if label != task.SHUFFLE:
                answer = read(task.grading.answer(label))
                target = bytes(letter for body in answer['plaintext'] for letter in body)
            correct, tied_count = {}, 0
            for record in task.grading.complete_lines(Path(cert['path'])):
                key, digest = record['witness'], record['text_sha256']
                text = key['plaintext']
                flat = replay(case.packet(), key)
                assert len(flat) == 1027 and text_hash(text) == digest and digest not in correct
                tied_count += matches(text, groups)
                correct[digest] = (sum(a == b for a, b in zip(flat, target, strict=True))
                                   if target else None)
            assert row['timing']['reaped'] and row['timing']['free_bytes_before'] >= task.FLOOR
            assert tied_count == row['texts_matching_ties'] and len(correct) == row['distinct_legal_texts']
            assert row['arm'] != 'tied' or len(correct) == tied_count
            assert row['C1_pick_sha256'] == sealed[name]['C1_pick_sha256']
            assert row['C1_correct'] == correct.get(row['C1_pick_sha256'])
            assert row['best_correct'] == (max(correct.values(), default=None) if target else None)
            checked[name] = dict(pool=cert, certificates=len(correct), messages=9 * len(correct), ties_matched=tied_count)
    assert len(checked) == 15
    ambiguity = task.key_ambiguity(spec)
    planted = read(task.OUT / 'STAGE0.json')['planted_key_ambiguity']
    for tag, row in planted.items():
        row['alternative_rows'] = {int(letter): move for letter, move in row['alternative_rows'].items()}
        assert ambiguity[tag] == row
    count = sum(row['certificates'] for row in checked.values())
    task.checkpoint('RETAINED_REPLAY', status='PASS', certificates=count, replayed_messages=9 * count,
                    runs=checked, all_four_key_ambiguity_witnesses_reproduced=True,
                    note='Replayed each retained key, checked copy ties and reconciled best scores, C1 seals and grades.')


if __name__ == '__main__':
    audit()
