"""Draw and seal a fresh repeat-free Finnish W4 practice packet and its shuffle."""
from collections import Counter
import ctypes
from pathlib import Path
from secrets import token_bytes
import sys

from cb1654_run import CUTS, FI, ROOT, WORK, verify
from cf1583_worker import prefix_packet
from fm1577_common import LENGTHS, awake, read, replay, write
import gp1581_pack as pack
from gp1581_runtime import pin
from ls1649_run import solver_packet


def generate(output, stop, plan_path, regenerate=False):
    assert awake() < stop
    plan = read(plan_path)
    for item in [plan['source'], plan['detector'], *plan['inputs'], *plan['files']]:
        verify(item)
    pack.DETECTOR = ROOT/plan['detector']['path']
    source = ROOT/plan['source']['path']
    raw = source.read_text(encoding='utf-8-sig')
    header, start, book = raw.partition('*** START OF THE PROJECT GUTENBERG EBOOK SEITSEMÄN VELJESTÄ ***')
    body, end, _ = book.partition('*** END OF THE PROJECT GUTENBERG EBOOK SEITSEMÄN VELJESTÄ ***')
    assert start and end and 'Aleksis Kivi' in header and '[eBook #11940]' in header
    destination = WORK/('tmp/replay_fi' if regenerate else '')
    if regenerate:
        for directory in ('inputs', 'answers'):
            (destination/directory).mkdir(parents=True, exist_ok=True)
    body_path = destination/'inputs/pg11940-body.txt'
    with body_path.open('x', encoding='utf-8') as stream:
        stream.write(body.strip()+'\n')
    language_book = dict(body=pin(body_path))
    seed_path = WORK/'answers/fi31.master.bin'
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
    text, holes, trace = pack.root_text(FI, language_book, geo, branches, master, stop)
    cipher, q, rows, readers, draws = pack.root_key(FI, 'floor', 31, text, geo, master, stop)
    plant = pack.packet_payload(FI, 'plant', cipher, geo, 31, 'floor', ladder)
    assert plant['openings'] == geo['opening_pairs'] and len(plant['openings']) == 36
    key = dict(q=q, T=rows, plaintext=text, sites=readers)
    assert replay(pack.materialize(plant, text, readers), key, 'W4') == 9
    copies = pack.copy_checks(geo, holes, text, cipher, q, rows)

    mask = [[0]*cut+[-1]*(length-cut) for cut, length in zip(CUTS, LENGTHS, strict=True)]
    protected = {tuple(cell) for pair in geo['S3']['fixed_background'] for cell in pair}
    shuffled, changes = pack.SOURCE['matched_null'](cipher, mask, protected,
                                                      pack.seed(master, FI, 'suffix-shuffle'))
    null = pack.packet_payload(FI+'-shuffle', 'shuffle', shuffled, geo, 31, 'floor', ladder)
    assert null['openings'] == plant['openings']
    assert pack.distinct_adjacent(cipher) and pack.distinct_adjacent(shuffled)
    for cut, left, right in zip(CUTS, cipher, shuffled, strict=True):
        assert left[:cut] == right[:cut] and left != right
        assert Counter(left[cut:]) == Counter(right[cut:])
    crib = [line[:cut]+[None]*(len(line)-cut) for cut, line in zip(CUTS, text, strict=True)]
    inputs, public = [], []
    for packet in (plant, null):
        stem = destination/'inputs'/packet['id']
        full, crop, published = (stem.with_name(stem.name+suffix+'.json')
                                 for suffix in ('', '-prefix', '-public'))
        assert not any(path.exists() for path in (full, crop, published))
        query = solver_packet(packet, crib)
        write(full, query)
        write(crop, prefix_packet(query))
        write(published, packet)
        inputs.extend((pin(full), pin(crop)))
        public.append(pin(published))
    assert inputs[1]['sha256'] == inputs[3]['sha256']
    answer = destination/'answers'/f'{FI}.answer.json'
    assert not answer.exists()
    write(answer, key | dict(source_draw=trace, key_draw=draws))
    assert awake() < stop
    write(output, dict(status='PASS', language='fi', cards=31, known_letters=sum(CUTS),
                       full_letters=sum(LENGTHS), nine_message_replay=True, floor_readers=readers,
                       paired_openings=36, suffix_histograms_matched=9, shuffle_changes=changes,
                       source_body=language_book['body'], worker_inputs=inputs, public_packets=public,
                       answer_commitment=pin(answer), seed_commitment=pin(seed_path), **copies))


if __name__ == '__main__':
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    out, stop, plan, *mode = sys.argv[1:]
    assert mode in ([], ['--regenerate'])
    generate(Path(out), float(stop), Path(plan), regenerate=bool(mode))
