"""Generate one fresh practice plant and matched tail shuffle with the 1605 recipe."""
from collections import Counter
from pathlib import Path
import ctypes
from secrets import token_bytes
import sys

import gp1581_pack as pack
from fm1577_common import LENGTHS, awake, read, replay, write
from gp1581_runtime import pin
from ls1649_run import CUTS, FRESH, OUT, ROOT, WORK, input_path, solver_packet, verify
from cf1583_worker import prefix_packet


def generate(output, stop, regenerate=False):
    assert awake() < stop
    plan = read(OUT/'FREEZE.json')
    detector = plan['detector']
    pack.DETECTOR = ROOT/detector['path']
    verify(pack.DETECTOR, detector)
    book = plan['language_source']
    verify(ROOT/book['body']['path'], book['body'])
    seed_path = WORK/'answers'/'en31.master.bin'
    if regenerate:
        master = seed_path.read_bytes()
        assert len(master) == 32
    else:
        master = token_bytes(32)
        with seed_path.open('xb') as stream:
            stream.write(master)
    geo, branches = pack.read_geometry()
    ladder = pack.masks()
    assert ladder['899'] == CUTS
    plain, holes, trace = pack.root_text(FRESH, book, geo, branches, master, stop)
    cipher, q, rows, readers, draws = pack.root_key(FRESH, 'floor', 31, plain, geo, master, stop)
    public = pack.packet_payload(FRESH, 'plant', cipher, geo, 31, 'floor', ladder)
    key = dict(q=q, T=rows, plaintext=plain, sites=readers)
    assert replay(pack.materialize(public, plain, readers), key, 'W4') == 9
    assert public['openings'] == geo['opening_pairs'] and len(public['openings']) == 36
    copies = pack.copy_checks(geo, holes, plain, cipher, q, rows)
    mask = [[0]*cut + [-1]*(n-cut) for cut, n in zip(CUTS, LENGTHS, strict=True)]
    protected = {tuple(cell) for pair in geo['S3']['fixed_background'] for cell in pair}
    null_cipher, changes = pack.SOURCE['matched_null'](cipher, mask, protected,
                                                       pack.seed(master, FRESH, 'suffix-shuffle'))
    null = pack.packet_payload(FRESH+'-shuffle', 'shuffle', null_cipher, geo, 31, 'floor', ladder)
    assert null['openings'] == public['openings']
    assert pack.distinct_adjacent(cipher) and pack.distinct_adjacent(null_cipher)
    for cut, left, right in zip(CUTS, cipher, null_cipher, strict=True):
        assert left[:cut] == right[:cut] and Counter(left[cut:]) == Counter(right[cut:]) and left != right
    crib = [line[:cut]+[None]*(len(line)-cut) for cut, line in zip(CUTS, plain, strict=True)]
    inputs, public_pins = [], []
    for packet in (public, null):
        label = packet['id']
        full, crop = input_path(label), input_path(label, True)
        query = solver_packet(packet, crib)
        write(full, query)
        write(crop, prefix_packet(query))
        public_path = WORK/'inputs'/f'{label}-public.json'
        write(public_path, packet)
        inputs.extend((pin(full), pin(crop)))
        public_pins.append(pin(public_path))
    assert read(input_path(FRESH, True)) == read(input_path(FRESH+'-shuffle', True))
    answer = WORK/'answers'/f'{FRESH}.answer.json'
    write(answer, key | dict(source_draw=trace, key_draw=draws))
    assert awake() < stop
    write(output, dict(status='PASS', cards=31, language='en', source_pin=book['body'],
                       worker_inputs=inputs, public_packets=public_pins, answer_commitment=pin(answer), seed_commitment=pin(seed_path),
                       messages=9, supplied_letters=sum(CUTS), full_letters=sum(LENGTHS),
                       exact_planted_messages=9, floor_readers=readers, legal_rows=len(rows),
                       paired_openings=36, suffix_histograms_matched=9, shuffle_changes=changes, **copies))


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    output, stop, *mode = sys.argv[1:]
    assert mode in ([], ['--regenerate'])
    generate(Path(output), float(stop), regenerate=bool(mode))
